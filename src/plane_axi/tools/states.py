"""State（工作项状态）相关 axi 工具。"""

from typing import Annotated, Literal

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_STATE_EXAMPLE = {
    "id": "7a...",
    "name": "In Progress",
    "color": "#f59e0b",
    "group": "started",
    "project": "9e...",
}


@tool(
    description="列出 Plane 项目下的所有工作项状态（state）",
    output_example={"results": [_STATE_EXAMPLE], "count": 1},
)
def list_states(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/states/"
    )


@tool(
    description="在 Plane 项目中创建一个新的工作项状态（state）",
    output_example=_STATE_EXAMPLE,
)
def create_state(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str, Field(description="状态名称")],
    color: Annotated[str, Field(description="状态颜色，十六进制，如 #f59e0b")],
    group: Annotated[
        Literal["backlog", "unstarted", "started", "completed", "cancelled"],
        Field(description="状态所属分组"),
    ],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {"name": name, "color": color, "group": group}
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/states/", body
    )
