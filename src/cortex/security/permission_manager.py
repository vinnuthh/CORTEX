
from enum import Enum


class PermissionLevel(Enum):
    SAFE = "safe"
    REQUIRES_APPROVAL = "requires_approval"
    BLOCKED = "blocked"


class PermissionManager:

    def __init__(self):

        self.permissions = {
            "calculator": PermissionLevel.SAFE,
            "read_file": PermissionLevel.SAFE,
            "write_file": PermissionLevel.REQUIRES_APPROVAL,
            "send_message": PermissionLevel.REQUIRES_APPROVAL,
            "delete_file": PermissionLevel.REQUIRES_APPROVAL,
        }

    def get_permission(self, tool_name):

        return self.permissions.get(
            tool_name,
            PermissionLevel.REQUIRES_APPROVAL
        )

    def requires_approval(self, tool_name):

        permission = self.get_permission(tool_name)

        return permission == PermissionLevel.REQUIRES_APPROVAL

    def is_blocked(self, tool_name):

        permission = self.get_permission(tool_name)

        return permission == PermissionLevel.BLOCKED

    def register_permission(self, tool_name, permission_level):

        if not isinstance(permission_level, PermissionLevel):
            raise ValueError("Invalid permission level.")

        self.permissions[tool_name] = permission_level
