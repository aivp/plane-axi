"""Plane 资产（附件/图片）相关 axi 工具。

Plane 工作项描述或评论中的图片/文件链接形如：
  /api/assets/v2/workspaces/{workspace_slug}/{asset_id}/

这是前端受保护地址，依赖登录态 Cookie，API key 无法直接访问。
本工具将其转换为 /api/v1/assets/v2/... 接口，用 API key 换取临时下载 URL。

官方 Plane MCP server 的附件工具只覆盖「附件」列表，不覆盖描述与评论正文里
内嵌的 /api/assets/v2/... 链接，因此本包保留这两个工具。
"""

import re
from collections.abc import Iterator
from typing import Annotated

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WorkspaceSlug, resolve_workspace_slug

# 匹配 Plane 资产 URL 中的 workspace_slug 和 asset_id
_ASSET_PATH_RE = re.compile(
    r"/api/assets/v2/workspaces/(?P<slug>[^/]+)/(?P<asset_id>[^/?#]+)/?"
)


def _iter_asset_refs(text: str) -> Iterator[tuple[str, str]]:
    """按出现顺序产出文本中的 (slug, asset_id)，同一资产只产出一次。

    这里是唯一读取正则命名分组的地方，改 _ASSET_PATH_RE 只需同步此函数。
    """
    seen = set()
    for m in _ASSET_PATH_RE.finditer(text):
        ref = m.group("slug", "asset_id")
        if ref not in seen:
            seen.add(ref)
            yield ref


def _fetch_asset(client: PlaneClient, slug: str, asset_id: str) -> dict:
    """调用 v1 资产接口换取临时下载 URL。"""
    return client.get(f"/api/v1/assets/v2/workspaces/{slug}/{asset_id}/")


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
                "- 仅 asset_id（此时才会用到 workspace_slug 参数）\n"
                "前两种形式自带 slug，以链接为准，workspace_slug 参数被忽略。"
            )
        ),
    ],
    workspace_slug: WorkspaceSlug = None,
) -> dict:
    client = PlaneClient.from_env()

    # 链接里带 slug 时以链接为准；否则把入参当 asset_id，slug 走传参 / 环境变量
    ref = next(_iter_asset_refs(asset_url), None)
    if ref:
        slug, asset_id = ref
    else:
        asset_id = asset_url.strip("/")
        slug = resolve_workspace_slug(workspace_slug)

    return _fetch_asset(client, slug, asset_id)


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
) -> list[dict]:
    client = PlaneClient.from_env()

    results = []
    # slug 一律取自链接本身（正则要求该段非空），故本工具没有 workspace_slug 参数
    for slug, asset_id in _iter_asset_refs(description):
        href = f"/api/assets/v2/workspaces/{slug}/{asset_id}/"
        # 单个链接失败不影响其余链接，逐条记录 error
        try:
            data = _fetch_asset(client, slug, asset_id)
            results.append({"href": href, "asset_id": asset_id, **data})
        except Exception as exc:
            results.append({"href": href, "asset_id": asset_id, "error": str(exc)})

    return results
