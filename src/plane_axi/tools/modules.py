"""Module（模块）相关 axi 工具。"""

from typing import Annotated, Literal

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_MODULE_EXAMPLE = {
    "id": "m1...",
    "name": "Authentication",
    "status": "in-progress",
    "start_date": "2026-07-01",
    "target_date": "2026-07-20",
    "project": "9e...",
}


@tool(
    description="列出 Plane 项目下的所有模块（module）",
    output_example={"results": [_MODULE_EXAMPLE], "count": 1},
)
def list_modules(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/"
    )


@tool(
    description="获取单个模块（module）的详情",
    output_example=_MODULE_EXAMPLE,
)
def get_module(
    project_id: Annotated[str, Field(description="项目 UUID")],
    module_id: Annotated[str, Field(description="模块 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/{module_id}/"
    )


@tool(
    description="在 Plane 项目中创建一个新模块（module）",
    output_example=_MODULE_EXAMPLE,
)
def create_module(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str, Field(description="模块名称")],
    status: Annotated[
        Literal[
            "backlog", "planned", "in-progress", "paused", "completed", "cancelled"
        ]
        | None,
        Field(description="模块状态"),
    ] = None,
    start_date: Annotated[
        str | None, Field(description="开始日期，格式 YYYY-MM-DD")
    ] = None,
    target_date: Annotated[
        str | None, Field(description="目标完成日期，格式 YYYY-MM-DD")
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "status": status,
        "start_date": start_date,
        "target_date": target_date,
    }
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/", body
    )


@tool(
    description="列出某个模块（module）内包含的工作项",
    output_example={
        "results": [{"id": "mi...", "issue": "1a...", "module": "m1..."}],
        "count": 1,
    },
)
def list_module_work_items(
    project_id: Annotated[str, Field(description="项目 UUID")],
    module_id: Annotated[str, Field(description="模块 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/{module_id}/module-issues/"
    )


@tool(
    description="把一批工作项添加到某个模块（module）",
    output_example={"results": [{"id": "mi...", "issue": "1a...", "module": "m1..."}]},
)
def add_work_items_to_module(
    project_id: Annotated[str, Field(description="项目 UUID")],
    module_id: Annotated[str, Field(description="模块 UUID")],
    issue_ids: Annotated[list[str], Field(description="要加入的工作项 UUID 列表")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {"issues": issue_ids}
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/{module_id}/module-issues/",
        body,
    )


@tool(
    description="将某个工作项从模块（module）中移除",
    output_example={"status": "deleted"},
)
def remove_work_item_from_module(
    project_id: Annotated[str, Field(description="项目 UUID")],
    module_id: Annotated[str, Field(description="模块 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().delete(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/modules/{module_id}/module-issues/{issue_id}/"
    )
