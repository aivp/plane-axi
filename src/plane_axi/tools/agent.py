"""Agent（待 Agent 处理的工作项队列）相关 axi 工具。

官方 Plane MCP server 覆盖了项目 / 工作项 / 周期 / 模块等通用 CRUD，
但没有 agent issues queue 这套自定义端点（/api/v1/workspaces/{slug}/agent/issues/），
因此这三个工具由本包提供。
"""

from typing import Annotated, Literal

from axi import tool
from pydantic import Field

from plane_axi.client import PlaneClient, WorkspaceSlug, resolve_workspace_slug


AgentIssueStatus = Literal["pending", "running", "completed", "failed", "cancelled"]
AgentIssueUpdateStatus = Literal["completed", "failed"]


_ISSUE_EXAMPLE = {
    "issue": {"id": "uuid", "name": "Fix bug", "sequence_id": 15},
    "status": "running",
    "repository": {"full_name": "aivp/repo", "html_url": "https://github.com/aivp/repo"},
    "base_branch": "main",
    "work_branch": "ai/TI-15-fix-bug",
}


@tool(
    description="获取工作区中待 Agent 处理的工作项列表（agent issues queue），默认只返回 pending 状态。可按项目、仓库、目标分支过滤，ready=True 时只返回已关联仓库且配置了 base_branch 的条目",
    output_example={"results": [_ISSUE_EXAMPLE]},
)
def list_agent_issues(
    status: Annotated[
        AgentIssueStatus, Field(description="按 Agent 状态过滤，默认 pending")
    ] = "pending",
    project_id: Annotated[str | None, Field(description="按项目 UUID 过滤")] = None,
    repository_id: Annotated[str | None, Field(description="按 GitHub 仓库 UUID 过滤")] = None,
    base_branch: Annotated[str | None, Field(description="按目标分支名过滤")] = None,
    ready: Annotated[bool, Field(description="只返回已关联仓库且有 base_branch 的条目（默认 True）")] = True,
    limit: Annotated[int, Field(description="返回条数，1-100", ge=1, le=100)] = 100,
    workspace_slug: WorkspaceSlug = None,
) -> dict:
    slug = resolve_workspace_slug(workspace_slug)
    params = {
        "status": status,
        "project_id": project_id,
        "repository_id": repository_id,
        "base_branch": base_branch,
        "ready": "true" if ready else "false",
        "limit": limit,
    }
    return PlaneClient.from_env().get(
        f"/api/v1/workspaces/{slug}/agent/issues/", params=params
    )


@tool(
    description="Agent 认领指定工作项（claim），成功后状态从 pending 变为 running，并返回工作分支名",
    output_example=_ISSUE_EXAMPLE,
)
def claim_agent_issue(
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    agent_id: Annotated[str, Field(description="调用方 Agent 实例标识，写入 claimed_by")],
    workspace_slug: WorkspaceSlug = None,
) -> dict:
    slug = resolve_workspace_slug(workspace_slug)
    return PlaneClient.from_env().post(
        f"/api/v1/workspaces/{slug}/agent/issues/{issue_id}/claim/",
        {"agent_id": agent_id},
    )


@tool(
    description="更新 Agent 工作项状态及相关字段。completed 时需传 pr_url；failed 时需传 last_error；其余字段均可选",
    output_example=_ISSUE_EXAMPLE,
)
def update_agent_issue(
    issue_id: Annotated[str, Field(description="工作项 UUID")],
    status: Annotated[AgentIssueUpdateStatus, Field(description="终态：completed（需传 pr_url）或 failed（需传 last_error）")],
    agent_id: Annotated[str | None, Field(description="Agent 实例标识，建议传入防止误写回")] = None,
    pr_url: Annotated[str | None, Field(description="PR 地址，status=completed 时必填")] = None,
    work_branch: Annotated[str | None, Field(description="工作分支，传入会覆盖 claim 时生成的分支")] = None,
    last_error: Annotated[str | None, Field(description="错误摘要，status=failed 时必填")] = None,
    workspace_slug: WorkspaceSlug = None,
) -> dict:
    slug = resolve_workspace_slug(workspace_slug)
    body = {"status": status, "agent_id": agent_id, "pr_url": pr_url, "work_branch": work_branch, "last_error": last_error}
    return PlaneClient.from_env().patch(
        f"/api/v1/workspaces/{slug}/agent/issues/{issue_id}/", body
    )
