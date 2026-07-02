"""User 相关 axi 工具。"""

from axi import tool

from plane_axi.client import PlaneClient


@tool(
    description="获取当前 API Key 对应的 Plane 用户信息（当前用户 / me）",
    output_example={
        "id": "b1c2...",
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada@example.com",
        "display_name": "ada",
        "is_active": True,
    },
)
def get_current_user() -> dict:
    return PlaneClient.from_env().get("/api/v1/users/me/")
