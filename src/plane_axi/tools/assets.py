"""Plane 资产（附件/图片）相关 axi 工具。

Plane 工作项描述或评论中的图片/文件链接形如：
  /api/assets/v2/workspaces/{workspace_slug}/{asset_id}/

这是前端受保护地址，依赖登录态 Cookie，API key 无法直接访问。
本工具将其转换为 /api/v1/assets/v2/... 接口，用 API key 换取临时下载 URL。
"""

import re
from typing import Annotated

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug

# 匹配 Plane 资产 URL 中的 workspace_slug 和 asset_id
_ASSET_PATH_RE = re.compile(
    r"/api/assets/v2/workspaces/(?P<slug>[^/]+)/(?P<asset_id>[^/?#]+)/?"
)


def _parse_asset_url(asset_url: str) -> tuple[str, str] | None:
    """从资产 URL 中解析出 (workspace_slug, asset_id)，失败返回 None。"""
    m = _ASSET_PATH_RE.search(asset_url)
    if not m:
        return None
    return m.group("slug"), m.group("asset_id")


@tool(
    description=(
        "将 Plane 工作项中的受保护资产链接（/api/assets/v2/...）转换为可直接下载的临时 URL。"
        "Plane 描述/评论里的图片、附件链接依赖登录态，外部服务无法直接访问；"
        "本工具通过 API key 调用 /api/v1/assets/v2/... 接口，换取 asset_url 临时下载地址。"
        "asset_url 有效期有限，应立即使用。"
        "如需批量处理，请对每个链接分别调用本工具。"
    ),
    output_example={
        "asset_id": "abc123",
        "asset_url": "https://s3.example.com/bucket/file.png?X-Amz-Expires=3600&...",
        "filename": "screenshot.png",
        "size": 204800,
        "is_uploaded": True,
    },
)
def get_asset_download_url(
    asset_url: Annotated[
        str,
        Field(
            description=(
                "Plane 资产原始链接，支持以下格式：\n"
                "- 完整 URL：https://plane.example.com/api/assets/v2/workspaces/{slug}/{id}/\n"
                "- 路径片段：/api/assets/v2/workspaces/{slug}/{id}/\n"
                "- 仅 asset_id（需同时提供 workspace_slug）"
            )
        ),
    ],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    """换取 Plane 资产临时下载 URL。"""
    client = PlaneClient.from_env()

    # 尝试从 URL 中解析 slug 和 asset_id
    parsed = _parse_asset_url(asset_url)
    if parsed:
        slug, asset_id = parsed
    else:
        # asset_url 可能直接是 asset_id
        asset_id = asset_url.strip("/")
        slug = workspace_slug
        if not slug:
            raise ValueError(
                "无法从 asset_url 中解析 workspace_slug，请通过 workspace_slug 参数显式传入"
            )

    path = f"/api/v1/assets/v2/workspaces/{slug}/{asset_id}/"
    return client.get(path)


@tool(
    description=(
        "从 Plane 工作项描述（HTML/Markdown 文本）中提取所有资产链接，"
        "并批量换取临时下载 URL。"
        "适用于处理工作项描述包含多张图片或多个附件的场景。"
        "返回列表，每项含原始 href、asset_id 及 asset_url（临时下载地址）；"
        "若某个链接换取失败，对应项的 error 字段会说明原因。"
    ),
    output_example=[
        {
            "href": "/api/assets/v2/workspaces/aidong/abc123/",
            "asset_id": "abc123",
            "asset_url": "https://s3.example.com/file.png?token=...",
            "filename": "screenshot.png",
        },
        {
            "href": "/api/assets/v2/workspaces/aidong/def456/",
            "asset_id": "def456",
            "error": "404 Not Found",
        },
    ],
)
def extract_and_resolve_assets(
    description: Annotated[
        str,
        Field(description="工作项描述文本（HTML 或 Markdown），将从中提取所有 /api/assets/v2/... 链接"),
    ],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> list[dict]:
    """从工作项描述中提取资产链接并批量换取临时下载 URL。"""
    client = PlaneClient.from_env()

    # 提取所有匹配的资产路径
    matches = _ASSET_PATH_RE.findall(description)
    if not matches:
        return []

    results = []
    seen = set()
    for slug, asset_id in matches:
        href = f"/api/assets/v2/workspaces/{slug}/{asset_id}/"
        if href in seen:
            continue
        seen.add(href)

        effective_slug = slug or workspace_slug
        path = f"/api/v1/assets/v2/workspaces/{effective_slug}/{asset_id}/"
        try:
            data = client.get(path)
            results.append({"href": href, "asset_id": asset_id, **data})
        except Exception as exc:
            results.append({"href": href, "asset_id": asset_id, "error": str(exc)})

    return results
