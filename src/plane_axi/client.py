"""PlaneClient：封装 httpx，从环境变量读取 Plane API 配置。"""

import atexit
import functools
import os
from typing import Annotated, Any

import httpx
from pydantic import Field

# 请求超时（秒）：连接 / 读取 / 写入均适用，避免个别慢请求无限期挂起。
_TIMEOUT = httpx.Timeout(30.0)


def _compact(data: dict | None) -> dict | None:
    """丢弃值为 None 的字段，只保留调用方显式给出的键；None 原样返回。"""
    if data is None:
        return None
    return {k: v for k, v in data.items() if v is not None}


class PlaneClient:
    def __init__(self, base_url: str, api_key: str):
        self._base = base_url.rstrip("/")
        # 复用同一个 httpx.Client，跨调用共享连接池（keep-alive），并统一超时。
        self._client = httpx.Client(
            headers={"X-Api-Key": api_key, "Content-Type": "application/json"},
            timeout=_TIMEOUT,
        )
        atexit.register(self._client.close)

    @classmethod
    @functools.cache
    def from_env(cls) -> "PlaneClient":
        """进程内单例：native tool 加载后环境变量固定，缓存实例以复用连接池。"""
        base_url = os.environ.get("PLANE_BASE_URL", "")
        api_key = os.environ.get("PLANE_API_KEY", "")
        if not base_url or not api_key:
            raise RuntimeError("PLANE_BASE_URL and PLANE_API_KEY must be set")
        return cls(base_url, api_key)

    def get(self, path: str, params: dict | None = None) -> Any:
        resp = self._client.get(f"{self._base}{path}", params=_compact(params))
        resp.raise_for_status()
        return resp.json()

    def post(self, path: str, body: dict) -> Any:
        resp = self._client.post(f"{self._base}{path}", json=_compact(body))
        resp.raise_for_status()
        return resp.json()

    def patch(self, path: str, body: dict) -> Any:
        resp = self._client.patch(f"{self._base}{path}", json=_compact(body))
        resp.raise_for_status()
        return resp.json()

    def delete(self, path: str) -> Any:
        resp = self._client.delete(f"{self._base}{path}")
        resp.raise_for_status()
        return resp.json() if resp.content else {"status": "deleted"}


def default_workspace_slug() -> str | None:
    """PLANE_WORKSPACE_SLUG 环境变量，作为工具参数默认值。"""
    return os.environ.get("PLANE_WORKSPACE_SLUG") or None


# 所有工具共享的 workspace_slug 参数注解与默认值（描述只在此处维护一处）。
WorkspaceSlug = Annotated[
    str | None,
    Field(description="工作区 slug；默认取环境变量 PLANE_WORKSPACE_SLUG"),
]
WORKSPACE_SLUG = default_workspace_slug()
