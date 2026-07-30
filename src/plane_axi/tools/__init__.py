"""导入工具模块，触发 @tool 注册。

axi 通过 pyproject.toml 的 entry_points 加载本包，import 这里的模块
即完成工具注册。Plane 的通用 CRUD 能力由官方 MCP server 提供（见 README），
本包只保留官方 MCP 没有的自定义端点：agent issue 队列与资产下载。
"""

from plane_axi.tools import agent, assets  # noqa: F401
