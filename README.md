# plane-axi

**plane-axi** 把 [Plane](https://plane.so) 的公开 REST API 封装为一组 [axi](../axi) 原生工具。
它直接对接 Plane 官方的 `/api/v1/...` 端点（个人 API Key 鉴权），把项目、工作项、状态、
标签、周期、模块、成员以及 Agent 队列等能力，暴露成可以直接在命令行调用的 axi 工具。
安装后即可通过 `axi run plane/<tool>` 使用，无需自行处理 HTTP、鉴权与分页细节。

## 安装

```bash
pip install -e ./axi          # 先装 axi 框架
pip install -e ./plane-axi    # 再装本包，entry_points 会让 axi 自动发现工具
```

## 配置（环境变量）

| 变量 | 必须 | 说明 |
|---|---|---|
| `PLANE_BASE_URL` | 是 | Plane 实例地址，如 `https://plane.example.com` |
| `PLANE_API_KEY` | 是 | 个人 API Key，用于 `X-Api-Key` 请求头 |
| `PLANE_WORKSPACE_SLUG` | 否 | 默认工作区 slug，未设时需在每次调用时传 `workspace_slug` |

> 所有工具都带一个 `workspace_slug` 参数，默认取自 `PLANE_WORKSPACE_SLUG`，可在单次调用时传参覆盖。

## 快速开始

```bash
axi list plane                       # 列出所有 plane 工具
axi describe plane/create_work_item  # 查看某个工具的参数 schema

# 列出当前工作区的所有项目
axi run plane/list_projects

# 查看某个项目下的工作项，按优先级过滤
axi run plane/list_work_items --project 9e1a... --priority high

# 按 assignee（指派人 UUID）过滤工作项，并按更新时间倒序
axi run plane/list_work_items --assignees b1c2... --order_by -updated_at

# 按标识符直接查单个工作项
axi run plane/get_work_item_by_identifier --identifier BE-42

# 全局搜索工作项
axi run plane/search_work_items --query "login bug"

# 创建一个工作项
axi run plane/create_work_item --project_id 9e1a... --name "Fix login bug" --priority high
```

> 多值参数（类型为 `list[str]`）按 axi 约定重复传入或按其列表语法传入，内部会以逗号拼接后发送给 Plane API。

## 工具参考

### user

#### `get_current_user`
获取当前 API Key 对应的 Plane 用户信息（当前用户 / me）。

无参数。

---

### projects

#### `list_projects`
列出 Plane 工作区下的所有项目（project）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_project`
获取单个 Plane 项目的详情。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_project`
在 Plane 工作区中创建一个新项目。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | str | ✓ | 项目名称 |
| `identifier` | str | ✓ | 项目标识符，大写字母，如 BE，用作工作项前缀 |
| `network` | int | | 可见性：0=私密(Secret)，2=公开(Public)（默认 `2`） |
| `description` | str | | 项目描述（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `update_project`
更新一个 Plane 项目（名称 / 描述 / 可见性均可选）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | | 新的项目名称（默认 `None`） |
| `description` | str | | 新的项目描述（默认 `None`） |
| `network` | int | | 可见性：0=私密(Secret)，2=公开(Public)（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `delete_project`
删除一个 Plane 项目。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_project_summary`
获取 Plane 项目的统计摘要（工作项数量、状态分布等）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### work_items

#### `list_work_items`
列出 Plane 工作区下的工作项（work item / issue），支持按项目、状态、状态分组、优先级、指派人、标签、创建人、提及、订阅、Cycle、Module、父工作项、日期范围等丰富的条件过滤，并支持排序（order_by）与游标翻页（cursor）。所有多值过滤参数在 Python 侧传 `list[str]`，内部会以逗号拼接后传给 API。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `state` | list[str] | | 按状态 UUID 过滤（多值，命中任一即匹配）（默认 `None`） |
| `state_group` | list[str] | | 按状态分组过滤，取值 backlog/unstarted/started/completed/cancelled（多值）（默认 `None`） |
| `priority` | list[str] | | 按优先级过滤，取值 urgent/high/medium/low/none（多值）（默认 `None`） |
| `assignees` | list[str] | | 按指派人用户 UUID 过滤（多值）（默认 `None`） |
| `labels` | list[str] | | 按标签 UUID 过滤（多值）（默认 `None`） |
| `created_by` | list[str] | | 按创建人用户 UUID 过滤（多值）（默认 `None`） |
| `mentions` | list[str] | | 按被提及人用户 UUID 过滤（多值）（默认 `None`） |
| `subscriber` | list[str] | | 按订阅人用户 UUID 过滤（多值）（默认 `None`） |
| `cycle` | list[str] | | 按 Cycle UUID 过滤（多值）（默认 `None`） |
| `module` | list[str] | | 按 Module UUID 过滤（多值）（默认 `None`） |
| `project` | list[str] | | 按项目 UUID 过滤（多值，用于跨项目查询）（默认 `None`） |
| `parent` | list[str] | | 按父工作项 UUID 过滤（多值）（默认 `None`） |
| `type` | str | | 状态类型快捷过滤，取值 all/backlog/active（默认 `None`） |
| `sub_issue` | bool | | 是否包含子工作项；True 包含，False 只显示顶层（默认 `False`） |
| `name` | str | | 按标题关键词模糊匹配（默认 `None`） |
| `start_date` | list[str] | | 按开始日期过滤，格式 `YYYY-MM-DD;after` 或 `YYYY-MM-DD;before`（多值，如区间需传两项）（默认 `None`） |
| `target_date` | list[str] | | 按截止日期过滤，格式同 start_date（多值）（默认 `None`） |
| `created_at` | list[str] | | 按创建时间过滤，格式同 start_date（多值）（默认 `None`） |
| `updated_at` | list[str] | | 按更新时间过滤，格式同 start_date（多值）（默认 `None`） |
| `order_by` | str | | 排序字段，前缀 `-` 表示降序，如 `-created_at`/`-updated_at`/`priority`/`state__name`（默认 `None`） |
| `limit` | int | | 每页返回条数（per_page），范围 1-100（默认 `100`） |
| `cursor` | str | | 翻页游标，取自上一页响应中的 next/prev cursor（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_work_item_by_id`
按工作项 UUID 获取单个工作项详情。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_work_item_by_identifier`
按工作项标识符（如 BE-42）获取单个工作项详情。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `identifier` | str | ✓ | 工作项标识符，形如 `<项目标识>-<序号>`，如 BE-42 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_work_item`
在 Plane 项目中创建一个新工作项（work item / issue）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | ✓ | 工作项标题 |
| `priority` | str | | 优先级，取值 urgent/high/medium/low/none（默认 `None`） |
| `state_id` | str | | 状态 UUID（默认 `None`） |
| `description_html` | str | | 工作项描述，HTML 格式（默认 `None`） |
| `assignee_ids` | list[str] | | 指派人用户 UUID 列表（默认 `None`） |
| `label_ids` | list[str] | | 标签 UUID 列表（默认 `None`） |
| `start_date` | str | | 开始日期，格式 YYYY-MM-DD（默认 `None`） |
| `due_date` | str | | 截止日期，格式 YYYY-MM-DD（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `update_work_item`
更新一个 Plane 工作项（所有字段可选，仅提交给出的字段）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `name` | str | | 工作项标题（默认 `None`） |
| `priority` | str | | 优先级，取值 urgent/high/medium/low/none（默认 `None`） |
| `state_id` | str | | 状态 UUID（默认 `None`） |
| `description_html` | str | | 工作项描述，HTML 格式（默认 `None`） |
| `assignee_ids` | list[str] | | 指派人用户 UUID 列表（默认 `None`） |
| `label_ids` | list[str] | | 标签 UUID 列表（默认 `None`） |
| `start_date` | str | | 开始日期，格式 YYYY-MM-DD（默认 `None`） |
| `due_date` | str | | 截止日期，格式 YYYY-MM-DD（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `delete_work_item`
删除一个 Plane 工作项。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `search_work_items`
在工作区内搜索工作项（按标题、序号、项目标识符匹配）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `query` | str | ✓ | 搜索关键词 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `list_work_item_comments`
列出某个工作项下的评论。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `add_work_item_comment`
给某个工作项添加一条评论。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `comment_html` | str | ✓ | 评论内容，HTML 格式 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `list_work_item_activities`
列出某个工作项的活动记录（变更历史）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### states

#### `list_states`
列出 Plane 项目下的所有工作项状态（state）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_state`
在 Plane 项目中创建一个新的工作项状态（state）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | ✓ | 状态名称 |
| `color` | str | ✓ | 状态颜色，十六进制，如 #f59e0b |
| `group` | str | ✓ | 状态所属分组，取值 backlog/unstarted/started/completed/cancelled |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### labels

#### `list_labels`
列出 Plane 项目下的所有标签（label）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_label`
在 Plane 项目中创建一个新标签（label）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | ✓ | 标签名称 |
| `color` | str | ✓ | 标签颜色，十六进制，如 #ef4444 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### cycles

#### `list_cycles`
列出 Plane 项目下的所有周期（cycle / sprint）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_cycle`
获取单个周期（cycle）的详情。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `cycle_id` | str | ✓ | 周期 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_cycle`
在 Plane 项目中创建一个新周期（cycle）。start_date 与 end_date 需成对提供。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | ✓ | 周期名称 |
| `start_date` | str | | 开始日期，格式 YYYY-MM-DD（默认 `None`） |
| `end_date` | str | | 结束日期，格式 YYYY-MM-DD（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `list_cycle_work_items`
列出某个周期（cycle）内包含的工作项。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `cycle_id` | str | ✓ | 周期 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `add_work_items_to_cycle`
把一批工作项添加到某个周期（cycle）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `cycle_id` | str | ✓ | 周期 UUID |
| `issue_ids` | list[str] | ✓ | 要加入的工作项 UUID 列表 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `remove_work_item_from_cycle`
将某个工作项从周期（cycle）中移除。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `cycle_id` | str | ✓ | 周期 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### modules

#### `list_modules`
列出 Plane 项目下的所有模块（module）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `get_module`
获取单个模块（module）的详情。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `module_id` | str | ✓ | 模块 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `create_module`
在 Plane 项目中创建一个新模块（module）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `name` | str | ✓ | 模块名称 |
| `status` | str | | 模块状态，取值 backlog/planned/in-progress/paused/completed/cancelled（默认 `None`） |
| `start_date` | str | | 开始日期，格式 YYYY-MM-DD（默认 `None`） |
| `target_date` | str | | 目标完成日期，格式 YYYY-MM-DD（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `list_module_work_items`
列出某个模块（module）内包含的工作项。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `module_id` | str | ✓ | 模块 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `add_work_items_to_module`
把一批工作项添加到某个模块（module）。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `module_id` | str | ✓ | 模块 UUID |
| `issue_ids` | list[str] | ✓ | 要加入的工作项 UUID 列表 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `remove_work_item_from_module`
将某个工作项从模块（module）中移除。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `module_id` | str | ✓ | 模块 UUID |
| `issue_id` | str | ✓ | 工作项 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

### members

#### `list_workspace_members`
列出 Plane 工作区下的所有成员。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `list_project_members`
列出某个 Plane 项目的所有成员。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `project_id` | str | ✓ | 项目 UUID |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

---

## Agent 工具

`agent` 模块提供一个「待 Agent 处理的工作项队列」（agent issues queue），用于让自动化
Agent 从工作区拉取待办工作项、认领并回写处理结果。它围绕三个工具构成一条标准调用流程：

```
list_agent_issues  →  claim_agent_issue  →  update_agent_issue
   （发现待办）          （认领 / 加锁）        （回写进度与结果）
```

### 状态流转

每个 Agent 工作项都带一个 `status`，取值范围：
`pending` / `running` / `completed` / `failed` / `cancelled`。

```
pending ──claim──▶ running ──┬──▶ completed   （需 pr_url）
                             ├──▶ failed      （需 last_error）
                             └──▶ cancelled
```

- `pending`：进入队列、等待被认领的初始状态（`list_agent_issues` 默认只返回该状态）。
- `running`：被某个 Agent 认领后进入处理中；`claim_agent_issue` 会自动完成 `pending → running` 并返回工作分支名。
- `completed` / `failed` / `cancelled`：终态，由 `update_agent_issue` 写入。

### 工具明细

#### `list_agent_issues`
获取工作区中待 Agent 处理的工作项列表（agent issues queue），默认只返回 pending 状态。可按项目、仓库、目标分支过滤，`ready=True` 时只返回已关联仓库且配置了 `base_branch` 的条目。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `status` | str | | 按 Agent 状态过滤，取值 pending/running/completed/failed/cancelled（默认 `pending`） |
| `project_id` | str | | 按项目 UUID 过滤（默认 `None`） |
| `repository_id` | str | | 按 GitHub 仓库 UUID 过滤（默认 `None`） |
| `base_branch` | str | | 按目标分支名过滤（默认 `None`） |
| `ready` | bool | | 只返回已关联仓库且有 base_branch 的条目（默认 `True`） |
| `limit` | int | | 返回条数，范围 1-100（默认 `100`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `claim_agent_issue`
Agent 认领指定工作项（claim），成功后状态从 pending 变为 running，并返回工作分支名。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `issue_id` | str | ✓ | 工作项 UUID |
| `agent_id` | str | ✓ | 调用方 Agent 实例标识，写入 `claimed_by` |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

#### `update_agent_issue`
更新 Agent 工作项状态及相关字段。`completed` 时需传 `pr_url`；`failed` 时需传 `last_error`；其余字段均可选。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `issue_id` | str | ✓ | 工作项 UUID |
| `status` | str | ✓ | Agent 状态：pending/running/completed/failed/cancelled |
| `agent_id` | str | | Agent 实例标识，建议传入防止误写回（默认 `None`） |
| `pr_url` | str | | PR 地址，status=completed 时必填（默认 `None`） |
| `work_branch` | str | | 工作分支，传入会覆盖 claim 时生成的分支（默认 `None`） |
| `last_error` | str | | 错误摘要，status=failed 时必填（默认 `None`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

### 注意事项

- **先认领再处理**：务必先 `claim_agent_issue` 拿到 `running` 状态和工作分支，再开始实际工作，避免多个 Agent 重复处理同一工作项。
- **回写带上 `agent_id`**：`update_agent_issue` 建议始终传入认领时使用的 `agent_id`，以防误写回不属于自己的工作项。
- **终态字段是强约束**：`status=completed` 必须提供 `pr_url`，`status=failed` 必须提供 `last_error`。
- **分支覆盖**：`update_agent_issue` 的 `work_branch` 会覆盖 `claim` 时自动生成的分支名，仅在确需修改时传入。
- **ready 过滤**：`list_agent_issues` 默认 `ready=True`，只返回已关联 GitHub 仓库且配置了 `base_branch` 的条目，确保 Agent 拿到的任务是可执行的。

---

> 所有工具的 `workspace_slug` 参数默认取 `PLANE_WORKSPACE_SLUG`，可在调用时覆盖。
