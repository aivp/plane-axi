"""导入所有工具模块，触发 @tool 注册。

axi 通过 pyproject.toml 的 entry_points 加载本包，import 这里的每个模块
即完成所有 Plane 工具的注册。
"""

from plane_axi.tools import (  # noqa: F401
    agent,
    assets,
    cycles,
    labels,
    members,
    modules,
    projects,
    states,
    user,
    work_items,
)
