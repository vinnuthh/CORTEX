
from cortex.agent.tool_registry import ToolRegistry
from cortex.security.permission_manager import (
    PermissionLevel,
    PermissionManager
)


def calculator(a: int, b: int):
    """Add two numbers."""
    return a + b


def multiply(a: int, b: int):
    """Multiply two numbers."""
    return a * b


def mock_approval_action(message: str):
    """
    Simulate an approval-required action.
    Does not perform any external action.
    """
    return (
        "User approval simulated for the action "
        "of preparing a project report"
    )


def create_default_tools():

    registry = ToolRegistry()
    permission_manager = PermissionManager()

    registry.register_tool(
        "calculator",
        "Adds two numbers. Parameters: a and b.",
        calculator
    )

    registry.register_tool(
        "multiply",
        "Multiplies two numbers. Parameters: a and b.",
        multiply
    )

    registry.register_tool(
        "mock_approval_action",
        (
            "Simulates an action requiring user approval. "
            "Does not contact external services or modify files. "
            "Parameter: message (string)."
        ),
        mock_approval_action
    )

    permission_manager.register_permission(
        "calculator",
        PermissionLevel.SAFE
    )

    permission_manager.register_permission(
        "multiply",
        PermissionLevel.SAFE
    )

    # mock_approval_action intentionally requires approval.

    return registry, permission_manager
