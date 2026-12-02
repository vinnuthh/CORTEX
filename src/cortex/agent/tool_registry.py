
class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register_tool(self, name, description, function):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tool name must be a non-empty string.")

        if not callable(function):
            raise ValueError("Tool function must be callable.")

        if name in self.tools:
            raise ValueError(f"Tool '{name}' is already registered.")

        self.tools[name] = {
            "description": description,
            "function": function
        }

    def get_tool(self, name):
        return self.tools.get(name)

    def tool_exists(self, name):
        return name in self.tools

    def get_tool_description(self, name):

        tool = self.get_tool(name)

        if tool is None:
            return None

        return tool["description"]

    def get_available_tools(self):

        return {
            name: details["description"]
            for name, details in self.tools.items()
        }

    def list_tools(self):
        return self.tools

    def execute_tool(self, name, *args, **kwargs):

        tool = self.get_tool(name)

        if tool is None:
            raise ValueError(f"Tool '{name}' is not available.")

        return tool["function"](*args, **kwargs)
