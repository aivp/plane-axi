"""Member（工作区 / 项目成员）相关 axi 工具。"""

from typing import Annotated

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_MEMBER_EXAMPLE = {
    "id": "pm...",
    "member": "b1...",
    "role": 20,
    "email": "ada@example.com",
    "display_name": "ada",
}


@tool(
    description="列出 Plane 工作区下的所有成员",
    output_example={"results": [_MEMBER_EXAMPLE], "count": 1},
)
def list_workspace_members(
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/members/"
    )


@tool(
    description="列出某个 Plane 项目的所有成员",
    output_example={"results": [_MEMBER_EXAMPLE], "count": 1},
)
def list_project_members(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/members/"
    )
