"""Label 相关 axi 工具。"""

from typing import Annotated

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_LABEL_EXAMPLE = {
    "id": "4c...",
    "name": "bug",
    "color": "#ef4444",
    "project": "9e...",
}


@tool(
    description="列出 Plane 项目下的所有标签（label）",
    output_example={"results": [_LABEL_EXAMPLE], "count": 1},
)
def list_labels(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/labels/"
    )


@tool(
    description="在 Plane 项目中创建一个新标签（label）",
    output_example=_LABEL_EXAMPLE,
)
def create_label(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str, Field(description="标签名称")],
    color: Annotated[str, Field(description="标签颜色，十六进制，如 #ef4444")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {"name": name, "color": color}
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/labels/", body
    )
