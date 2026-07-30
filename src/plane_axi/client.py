"""PlaneClient：封装 httpx，从环境变量读取 Plane API 配置。

在 HTTP MCP 模式下，PLANE_BASE_URL / PLANE_API_KEY / PLANE_WORKSPACE_SLUG
可通过 Axi-* request header 按请求注入（axi 0.0.8+），优先级高于进程环境变量。
因此所有配置读取均走 axi.env()，而非 os.environ.get()。
"""

import atexit
from typing import Annotated, Any

import httpx
from axi import env
from pydantic import Field

# 请求超时（秒）：连接 / 读取 / 写入均适用，避免个别慢请求无限期挂起。
_TIMEOUT = httpx.Timeout(30.0)

# 进程级共享连接池：不含凭据，仅复用 TCP 连接，凭据在每次请求时通过 headers 注入。
_shared_http = httpx.Client(
    headers={"Content-Type": "application/json"},
    timeout=_TIMEOUT,
)
atexit.register(_shared_http.close)


def _compact(data: dict | None) -> dict | None:
    """丢弃值为 None 的字段，只保留调用方显式给出的键；None 原样返回。"""
    if data is None:
        return None
    return {k: v for k, v in data.items() if v is not None}


class PlaneClient:
    """每次调用时从 axi.env() 读取凭据，支持 HTTP MCP 模式下的请求级隔离。"""

    def __init__(self, base_url: str, api_key: str):
        self._base = base_url.rstrip("/")
        self._auth_headers = {"X-Api-Key": api_key}

    @classmethod
    def from_env(cls) -> "PlaneClient":
        """从 axi.env() 读取配置，兼容进程环境变量和 HTTP MCP Axi-* header。"""
        base_url = env("PLANE_BASE_URL", "")
        api_key = env("PLANE_API_KEY", "")
        if not base_url or not api_key:
            raise RuntimeError("PLANE_BASE_URL and PLANE_API_KEY must be set")
        return cls(base_url, api_key)

    def get(self, path: str, params: dict | None = None) -> Any:
        resp = _shared_http.get(
            f"{self._base}{path}", params=_compact(params), headers=self._auth_headers
        )
        resp.raise_for_status()
        return resp.json()

    def post(self, path: str, body: dict) -> Any:
        resp = _shared_http.post(
            f"{self._base}{path}", json=_compact(body), headers=self._auth_headers
        )
        resp.raise_for_status()
        return resp.json()

    def patch(self, path: str, body: dict) -> Any:
        resp = _shared_http.patch(
            f"{self._base}{path}", json=_compact(body), headers=self._auth_headers
        )
        resp.raise_for_status()
        return resp.json()


# 所有工具共享的 workspace_slug 参数注解（描述只在此处维护一处）。
WorkspaceSlug = Annotated[
    str | None,
    Field(description="工作区 slug；默认取环境变量 PLANE_WORKSPACE_SLUG"),
]


def resolve_workspace_slug(workspace_slug: str | None) -> str:
    """显式传参优先，否则回落到 PLANE_WORKSPACE_SLUG（含请求级变量）。

    必须在工具函数体内调用而非做成参数默认值：默认值在模块 import 时求值，
    HTTP MCP 模式下拿不到按请求注入的 Axi-* 变量。
    """
    slug = workspace_slug or env("PLANE_WORKSPACE_SLUG", "")
    if not slug:
        raise RuntimeError(
            "workspace_slug 未提供，且 PLANE_WORKSPACE_SLUG 未设置"
        )
    return slug
