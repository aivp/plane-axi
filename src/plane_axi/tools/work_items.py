"""Work item（工作项 / issue）相关 axi 工具。"""

from typing import Annotated, Literal

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WORKSPACE_SLUG, WorkspaceSlug


Priority = Literal["urgent", "high", "medium", "low", "none"]


_ITEM_EXAMPLE = {
    "id": "1a2b...",
    "name": "Fix login bug",
    "sequence_id": 42,
    "priority": "high",
    "state": "7a...",
    "project": "9e...",
    "assignees": ["b1..."],
    "labels": ["4c..."],
    "start_date": "2026-07-01",
    "target_date": "2026-07-10",
}


@tool(
    description=(
        "列出 Plane 项目下的工作项（work item / issue）。"
        "支持按 order_by 排序（如 -created_at / priority / state__name）、"
        "按 external_id + external_source 精确定位外部同步的工作项，以及游标翻页（cursor）。"
        "注意：v1 REST API 不支持按 priority/state/assignee 等字段过滤，"
        "如需过滤请先拉回全量结果再在本地筛选，或改用 search_work_items。"
    ),
    output_example={"results": [_ITEM_EXAMPLE], "count": 1},
)
def list_work_items(
    project_id: Annotated[str, Field(description="项目 UUID")],
    order_by: Annotated[
        str | None,
        Field(description="排序字段，前缀 - 表示降序，如 -created_at / -updated_at / priority / state__name"),
    ] = None,
    external_id: Annotated[
        str | None, Field(description="外部系统 ID，与 external_source 配合可精确查单条")
    ] = None,
    external_source: Annotated[
        str | None, Field(description="外部系统来源标识，与 external_id 配合使用")
    ] = None,
    cursor: Annotated[
        str | None, Field(description="翻页游标，取自上一页响应中的 next/prev cursor")
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    params = {
        "order_by": order_by,
        "external_id": external_id,
        "external_source": external_source,
        "cursor": cursor,
    }
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/",
        params=params,
    )


@tool(
    description="按工作项 UUID 获取单个工作项详情",
    output_example=_ITEM_EXAMPLE,
)
def get_work_item_by_id(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/"
    )


@tool(
    description="按工作项标识符（如 BE-42）获取单个工作项详情",
    output_example=_ITEM_EXAMPLE,
)
def get_work_item_by_identifier(
    identifier: Annotated[
        str, Field(description="工作项标识符，形如 <项目标识>-<序号>，如 BE-42")
    ],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/work-items/{identifier}/"
    )


@tool(
    description="在 Plane 项目中创建一个新工作项（work item / issue）",
    output_example=_ITEM_EXAMPLE,
)
def create_work_item(
    project_id: Annotated[str, Field(description="项目 UUID")],
    name: Annotated[str, Field(description="工作项标题")],
    priority: Annotated[Priority | None, Field(description="优先级")] = None,
    state_id: Annotated[str | None, Field(description="状态 UUID")] = None,
    description_html: Annotated[
        str | None, Field(description="工作项描述，HTML 格式")
    ] = None,
    assignee_ids: Annotated[
        list[str] | None, Field(description="指派人用户 UUID 列表")
    ] = None,
    label_ids: Annotated[
        list[str] | None, Field(description="标签 UUID 列表")
    ] = None,
    start_date: Annotated[
        str | None, Field(description="开始日期，格式 YYYY-MM-DD")
    ] = None,
    due_date: Annotated[
        str | None, Field(description="截止日期，格式 YYYY-MM-DD")
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "priority": priority,
        "state": state_id,
        "description_html": description_html,
        "assignees": assignee_ids,
        "labels": label_ids,
        "start_date": start_date,
        "target_date": due_date,
    }
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/", body
    )


@tool(
    description="更新一个 Plane 工作项（所有字段可选，仅提交给出的字段）",
    output_example=_ITEM_EXAMPLE,
)
def update_work_item(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    name: Annotated[str | None, Field(description="工作项标题")] = None,
    priority: Annotated[Priority | None, Field(description="优先级")] = None,
    state_id: Annotated[str | None, Field(description="状态 UUID")] = None,
    description_html: Annotated[
        str | None, Field(description="工作项描述，HTML 格式")
    ] = None,
    assignee_ids: Annotated[
        list[str] | None, Field(description="指派人用户 UUID 列表")
    ] = None,
    label_ids: Annotated[
        list[str] | None, Field(description="标签 UUID 列表")
    ] = None,
    start_date: Annotated[
        str | None, Field(description="开始日期，格式 YYYY-MM-DD")
    ] = None,
    due_date: Annotated[
        str | None, Field(description="截止日期，格式 YYYY-MM-DD")
    ] = None,
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {
        "name": name,
        "priority": priority,
        "state": state_id,
        "description_html": description_html,
        "assignees": assignee_ids,
        "labels": label_ids,
        "start_date": start_date,
        "target_date": due_date,
    }
    return PlaneClient.from_env().patch(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/",
        body,
    )


@tool(
    description="删除一个 Plane 工作项",
    output_example={"status": "deleted"},
)
def delete_work_item(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().delete(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/"
    )


@tool(
    description="在工作区内搜索工作项（按标题、序号、项目标识符匹配）",
    output_example={"issues": [{"id": "1a...", "name": "Fix login bug", "sequence_id": 42}]},
)
def search_work_items(
    query: Annotated[str, Field(description="搜索关键词")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/work-items/search/",
        params={"search": query, "workspace_search": "true"},
    )


@tool(
    description="列出某个工作项下的评论",
    output_example={
        "results": [
            {"id": "c1...", "comment_html": "<p>looks good</p>", "actor": "b1..."}
        ],
        "count": 1,
    },
)
def list_work_item_comments(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/comments/"
    )


@tool(
    description="给某个工作项添加一条评论",
    output_example={"id": "c1...", "comment_html": "<p>looks good</p>", "actor": "b1..."},
)
def add_work_item_comment(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    comment_html: Annotated[str, Field(description="评论内容，HTML 格式")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    body = {"comment_html": comment_html}
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/comments/",
        body,
    )


@tool(
    description="列出某个工作项的活动记录（变更历史）",
    output_example={
        "results": [
            {"id": "a1...", "field": "priority", "old_value": "low", "new_value": "high"}
        ],
        "count": 1,
    },
)
def list_work_item_activities(
    project_id: Annotated[str, Field(description="项目 UUID")],
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    workspace_slug: WorkspaceSlug = WORKSPACE_SLUG,
) -> dict:
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/{issue_id}/activities/"
    )
