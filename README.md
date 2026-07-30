# plane-axi

**plane-axi** 把 Plane 的 **agent issue 队列**（`/api/v1/workspaces/{slug}/agent/issues/`）
和**资产下载**封装成 [axi](../axi) 原生工具。

Plane 的通用能力（项目、工作项、状态、标签、周期、模块、页面、成员……）已由官方
[Plane MCP server](https://pypi.org/project/plane-mcp-server/) 覆盖（139 个工具），
不需要再自己包一层 REST 调用。下面这 5 个工具是官方 MCP 没有的部分：

| 工具 | 作用 |
|---|---|
| `list_agent_issues` | 发现待处理的工作项（队列） |
| `claim_agent_issue` | 认领 / 加锁，`pending → running` |
| `update_agent_issue` | 回写终态（`completed` / `failed`） |
| `get_asset_download_url` | 单个受保护资产链接 → 临时下载 URL |
| `extract_and_resolve_assets` | 从描述文本批量提取资产链接并换取下载 URL |

前 3 个是我们自建的队列端点；后 2 个解决 Plane 描述/评论里的图片、附件链接
（`/api/assets/v2/...`）依赖登录态 Cookie、API key 无法直接访问的问题。

> 历史版本（≤ 0.1.0）共 40 个工具，本版只保留上面这 5 个，其余 35 个已删除、
> 改由官方 MCP 提供，迁移对照见文末[「从 0.1.0 迁移」](#从-010-迁移)。
> 旧实现保留在 `backup/pre-mcp-migration` 分支。

---

## 安装

```bash
pip install -e ./axi          # axi 框架（>=0.0.10）
pip install -e ./plane-axi    # 本包，entry_points 会让 axi 自动发现这 5 个工具
```

本包通过 `[project.entry-points."axi.native_tools"]` 声明自己，装完即生效，
`axi.json` 里**不需要**写 `nativeTools`。

## 配置

### 1. 在 axi 中注册官方 Plane MCP server

axi 通过 `axi.json` 的 `mcpServers` 字段连接 MCP server（配置文件默认路径
`~/.axi/axi.json`，可用 `AXI_CONFIG` 环境变量指向别处）。官方 MCP 的 stdio 形态
用 `uvx` 拉起，无需预先安装：

```json
{
  "mcpServers": {
    "plane_mcp": {
      "command": "uvx",
      "args": ["plane-mcp-server", "stdio"],
      "env": {
        "PLANE_BASE_URL": "https://plane.example.com",
        "PLANE_API_KEY": "plane_api_xxx",
        "PLANE_WORKSPACE_SLUG": "your-workspace"
      }
    }
  }
}
```

可直接复制仓库里的 `axi.json.example` 改用。

- **server 名用 `plane_mcp`，不要用 `plane`**：`plane` 已被本包的原生工具占用
  （工具全名是 `server/tool`）。分开命名后两边并存互不遮蔽：
  `plane/claim_agent_issue`（原生）+ `plane_mcp/list_work_items`（官方 MCP）。
- 凭据按 transport 选字段：stdio 型用 `env`（注入子进程），HTTP 型用 `headers`。
- 官方 MCP 也支持托管的远端形态（`https://mcp.plane.so/http/api-key/mcp`，
  PAT 走 `Authorization` / `X-Workspace-slug` header），自建实例用上面的 stdio 即可。

验证：

```bash
export AXI_CONFIG=~/.axi/axi.json
axi daemon start            # 官方 MCP 冷启动较慢，先显式拉起（见下方「已知问题」）
axi daemon status           # 期望：{"server_tools": {"plane_mcp": 139}, "native_tools": {"plane": 5}}
axi list
axi run plane_mcp/list_projects
axi run plane/list_agent_issues --limit 5
```

### 2. 环境变量（本包的 5 个原生工具）

| 变量 | 必须 | 说明 |
|---|---|---|
| `PLANE_BASE_URL` | 是 | Plane 实例地址，如 `https://plane.example.com` |
| `PLANE_API_KEY` | 是 | 个人 API Key，用于 `X-Api-Key` 请求头 |
| `PLANE_WORKSPACE_SLUG` | 否 | 默认工作区 slug，未设时需每次调用传 `workspace_slug` |

原生工具通过 `axi.env()` 读取这三个变量：CLI / stdio 形态下等价于读进程环境变量；
经 `axi mcp --transport http` 导出为共享 HTTP server 时，可由每个客户端通过
`Axi-Plane-Api-Key` 之类的请求头按请求注入，优先于进程环境变量。

> 官方 MCP 的凭据走 `axi.json` 的 `env` 字段，与这里的进程环境变量是两条独立通道，
> 各配一份即可（值通常相同）。

---

## Agent 工具参考

```
list_agent_issues  →  claim_agent_issue  →  update_agent_issue
   （发现待办）          （认领 / 加锁）        （回写进度与结果）
```

### 状态流转

```
pending ──claim──▶ running ──┬──▶ completed   （需 pr_url）
                             └──▶ failed      （需 last_error）
```

- `pending`：进入队列、等待认领的初始状态（`list_agent_issues` 默认只返回该状态）。
- `running`：被认领后处理中；`claim_agent_issue` 完成 `pending → running` 并返回工作分支名。
- `completed` / `failed`：终态，由 `update_agent_issue` 写入。
  （队列本身还支持 `cancelled`，可用 `list_agent_issues --status cancelled` 查询，
  但不由本工具写入。）

### `list_agent_issues`

获取工作区中待 Agent 处理的工作项列表，默认只返回 pending 状态。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `status` | str | | 按状态过滤，取值 pending/running/completed/failed/cancelled（默认 `pending`） |
| `project_id` | str | | 按项目 UUID 过滤 |
| `repository_id` | str | | 按 GitHub 仓库 UUID 过滤 |
| `base_branch` | str | | 按目标分支名过滤 |
| `ready` | bool | | 只返回已关联仓库且有 `base_branch` 的条目（默认 `True`） |
| `limit` | int | | 返回条数，1-100（默认 `100`） |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

### `claim_agent_issue`

认领指定工作项，成功后状态从 pending 变为 running，并返回工作分支名。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `issue_id` | str | ✓ | 工作项 UUID |
| `agent_id` | str | ✓ | 调用方 Agent 实例标识，写入 `claimed_by` |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

### `update_agent_issue`

更新工作项终态及相关字段。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `issue_id` | str | ✓ | 工作项 UUID |
| `status` | str | ✓ | `completed`（需 `pr_url`）或 `failed`（需 `last_error`） |
| `agent_id` | str | | Agent 实例标识，建议传入防止误写回 |
| `pr_url` | str | | PR 地址，`status=completed` 时必填 |
| `work_branch` | str | | 工作分支，传入会覆盖 claim 时生成的分支 |
| `last_error` | str | | 错误摘要，`status=failed` 时必填 |
| `workspace_slug` | str | | 工作区 slug（默认 `PLANE_WORKSPACE_SLUG`） |

### 注意事项

- **先认领再处理**：先 `claim_agent_issue` 拿到 `running` 和工作分支，再开始实际工作，
  避免多个 Agent 重复处理同一工作项。
- **回写带上 `agent_id`**：防止误写回不属于自己的工作项。
- **终态字段是强约束**：`completed` 必须给 `pr_url`，`failed` 必须给 `last_error`。
- **ready 过滤**：默认 `ready=True`，只返回已关联 GitHub 仓库且配置了 `base_branch`
  的条目，确保拿到的任务可执行。

---

## 资产工具参考

Plane 描述/评论里的图片、附件链接形如 `/api/assets/v2/workspaces/{slug}/{asset_id}/`，
这是前端受保护地址，依赖登录态 Cookie，**API key 无法直接访问**。这两个工具改走
`/api/v1/assets/v2/...` 接口，用 API key 换取带签名的临时下载 URL。

### `get_asset_download_url`

单个资产链接 → 临时下载 URL。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `asset_url` | str | ✓ | 完整 URL、`/api/assets/v2/...` 路径片段，或仅 `asset_id` |
| `workspace_slug` | str | | 工作区 slug；仅当 `asset_url` 只给了 `asset_id` 时才用到 |

`asset_url` 里带 slug 时以链接为准，`workspace_slug` 参数被忽略。

### `extract_and_resolve_assets`

从一段描述文本里正则提取**所有**资产链接并逐个换取下载 URL，链接去重。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `description` | str | ✓ | 工作项描述（HTML 或 Markdown） |

返回列表，每项含 `href` / `asset_id`，成功时带 `asset_url` 等字段，失败时带 `error`
（单个链接失败不影响其余链接）。没有匹配到链接时返回空列表。slug 一律取自链接本身，
因此本工具没有 `workspace_slug` 参数。

```bash
axi run plane/get_asset_download_url --asset_url '/api/assets/v2/workspaces/aidong/abc123/'
```

- **临时 URL 有效期有限**，拿到后应立即使用，不要缓存或持久化。

---

## 已知问题

- **`mcp` SDK 必须锁在 2.0 以下**。axi 0.0.10 读的是 `Tool.inputSchema`，该字段在
  `mcp` 2.0.0 里改名为 `input_schema`，装到 mcp 2.x 时**所有** MCP server 都会连接
  失败（daemon 日志里是 `AttributeError: 'Tool' object has no attribute 'inputSchema'`），
  表现为 `axi list` 里该 server 的工具数为 0。装 axi 时一并约束：

  ```bash
  pip install "axi-cli>=0.0.10" "mcp<2"
  ```

- **首次调用可能看不到 MCP 工具**。axi 拉起 daemon 后只等 3 秒；官方 MCP（uvx 冷启动
  + 139 个工具）通常超过这个窗口，于是第一条命令只返回原生工具。显式
  `axi daemon start` 后用 `axi daemon status` 确认 `server_tools.plane_mcp` 有值再用。

- daemon 日志在 `~/.axi/daemons/<配置路径哈希>.log`，MCP 连接失败的真实原因都在那里。

## 从 0.1.0 迁移

旧的 `plane/*` 工具基本都能在官方 MCP 里找到对应项（前缀换成 `plane_mcp/`）：

| 旧工具（0.1.0） | 官方 MCP 对应 |
|---|---|
| `get_current_user` | `get_me` |
| `list_projects` / `create_project` / `update_project` / `delete_project` | 同名 |
| `get_project` | `retrieve_project` |
| `get_project_summary` | 无直接对应（旧的是 `/projects/{id}/summary/`；官方侧最接近的是 `count_work_items` + `get_project_worklog_summary`） |
| `list_work_items` / `create_work_item` / `update_work_item` / `delete_work_item` / `search_work_items` | 同名 |
| `get_work_item_by_id` | `retrieve_work_item` |
| `get_work_item_by_identifier` | `retrieve_work_item_by_identifier` |
| `list_work_item_comments` / `list_work_item_activities` | 同名 |
| `add_work_item_comment` | `create_work_item_comment` |
| `list_states` / `create_state` / `list_labels` / `create_label` | 同名 |
| `list_cycles` / `create_cycle` / `list_cycle_work_items` | 同名 |
| `get_cycle` | `retrieve_cycle` |
| `add_work_items_to_cycle` / `remove_work_item_from_cycle` | `manage_cycle_work_items` |
| `list_modules` / `create_module` / `list_module_work_items` | 同名 |
| `get_module` | `retrieve_module` |
| `add_work_items_to_module` / `remove_work_item_from_module` | `manage_module_work_items` |
| `list_workspace_members` | `get_workspace_members` |
| `list_project_members` | `get_project_members` |
| `get_asset_download_url` / `extract_and_resolve_assets` | **无对应，因此本包保留**（见上方[「资产工具参考」](#资产工具参考)）。官方有 `list_work_item_attachments` / `get_work_item_attachment_download_url` / `read_work_item_attachment`，但只覆盖「附件」，不覆盖描述与评论正文里内嵌的 `/api/assets/v2/...` 图片链接 |

官方 MCP 还额外提供 initiatives、milestones、intake、pages、work logs、
work item types / relations / properties / links 等本包从未覆盖的能力。
