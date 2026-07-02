"""Cycle（周期 / 迭代）相关 axi 工具。"""

from typing import Annotated

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_CYCLE_EXAMPLE = {
    "id": "d1...",
    "name": "Sprint 1",
    "start_date": "2026-07-01",
    "end_date": "2026-07-14",
    "project": "9e...",
}


@tool(
    description="列出 Plane 项目下的所有周期（cycle / sprint）",
    output_example={"results": [_CYCLE_EXAMPLE], "count": 1},
)
def list_cycles(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/"
    )


@tool(
    description="获取单个周期（cycle）的详情",
    output_example=_CYCLE_EXAMPLE,
)
def get_cycle(
    project_id: Annotated[str, Field(description="项目 UUID")],
    cycle_id: Annotated[str, Field(description="周期 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/{cycle_id}/"
    )


@tool(
    description="在 Plane 项目中创建一个新周期（cycle）。start_date 与 end_date 需成对提供",
    output_example=_CYCLE_EXAMPLE,
)
def create_cycle(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str, Field(description="周期名称")],
    start_date: Annotated[
        str | None, Field(description="开始日期，格式 YYYY-MM-DD")
    ] = None,
    end_date: Annotated[
        str | None, Field(description="结束日期，格式 YYYY-MM-DD")
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "start_date": start_date,
        "end_date": end_date,
    }
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/", body
    )


@tool(
    description="列出某个周期（cycle）内包含的工作项",
    output_example={
        "results": [{"id": "ci...", "issue": "1a...", "cycle": "d1..."}],
        "count": 1,
    },
)
def list_cycle_work_items(
    project_id: Annotated[str, Field(description="项目 UUID")],
    cycle_id: Annotated[str, Field(description="周期 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/{cycle_id}/cycle-issues/"
    )


@tool(
    description="把一批工作项添加到某个周期（cycle）",
    output_example={"results": [{"id": "ci...", "issue": "1a...", "cycle": "d1..."}]},
)
def add_work_items_to_cycle(
    project_id: Annotated[str, Field(description="项目 UUID")],
    cycle_id: Annotated[str, Field(description="周期 UUID")],
    issue_ids: Annotated[list[str], Field(description="要加入的工作项 UUID 列表")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {"issues": issue_ids}
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/{cycle_id}/cycle-issues/",
        body,
    )


@tool(
    description="将某个工作项从周期（cycle）中移除",
    output_example={"status": "deleted"},
)
def remove_work_item_from_cycle(
    project_id: Annotated[str, Field(description="项目 UUID")],
    cycle_id: Annotated[str, Field(description="周期 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().delete(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/cycles/{cycle_id}/cycle-issues/{issue_id}/"
    )
