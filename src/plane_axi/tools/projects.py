"""Project 相关 axi 工具。"""

from typing import Annotated, Literal

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


_PROJECT_EXAMPLE = {
    "id": "9e1a...",
    "name": "Backend",
    "identifier": "BE",
    "description": "Backend services",
    "network": 2,
    "workspace": "3f...",
}


@tool(
    description="列出 Plane 工作区下的所有项目（project）",
    output_example={"results": [_PROJECT_EXAMPLE], "count": 1},
)
def list_projects(
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(f"/api/v1/workspaces/{workspace_slug}/projects/")


@tool(
    description="获取单个 Plane 项目的详情",
    output_example=_PROJECT_EXAMPLE,
)
def get_project(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/"
    )


@tool(
    description="在 Plane 工作区中创建一个新项目",
    output_example=_PROJECT_EXAMPLE,
)
def create_project(
    name: Annotated[str, Field(description="项目名称")],
    identifier: Annotated[
        str, Field(description="项目标识符，大写字母，如 BE，用作工作项前缀")
    ],
    network: Annotated[
        Literal[0, 2],
        Field(description="可见性：0=私密(Secret)，2=公开(Public)"),
    ] = 2,
    description: Annotated[str | None, Field(description="项目描述")] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "identifier": identifier,
        "network": network,
        "description": description,
    }
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/", body
    )


@tool(
    description="更新一个 Plane 项目（名称 / 描述 / 可见性均可选）",
    output_example=_PROJECT_EXAMPLE,
)
def update_project(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str | None, Field(description="新的项目名称")] = None,
    description: Annotated[str | None, Field(description="新的项目描述")] = None,
    network: Annotated[
        Literal[0, 2] | None,
        Field(description="可见性：0=私密(Secret)，2=公开(Public)"),
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "description": description,
        "network": network,
    }
    return PlaneClient.from_env().patch(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/", body
    )


@tool(
    description="删除一个 Plane 项目",
    output_example={"status": "deleted"},
)
def delete_project(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().delete(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/"
    )


@tool(
    description="获取 Plane 项目的统计摘要（工作项数量、状态分布等）",
    output_example={
        "total_issues": 42,
        "completed_issues": 10,
        "started_issues": 8,
        "backlog_issues": 24,
    },
)
def get_project_summary(
    project_id: Annotated[str, Field(description="项目 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/summary/"
    )
