
from cortex.security.permission_manager import (
    PermissionManager,
    PermissionLevel
)

permissions = PermissionManager()

tools = [
    "calculator",
    "read_file",
    "write_file",
    "send_message",
    "delete_file",
    "unknown_tool"
]

for tool in tools:

    permission = permissions.get_permission(tool)

    print(f"\nTool: {tool}")
    print("Permission:", permission.value)
    print("Requires approval:", permissions.requires_approval(tool))
    print("Blocked:", permissions.is_blocked(tool))


# Test changing a permission
permissions.register_permission(
    "calculator",
    PermissionLevel.BLOCKED
)

print("\nAFTER CHANGING CALCULATOR PERMISSION:")
print(permissions.get_permission("calculator").value)
