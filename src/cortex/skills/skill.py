
class Skill:

    def __init__(
        self,
        name: str,
        description: str,
        tools: list[str],
        instructions: str = ""
    ):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Skill name must be a non-empty string.")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Skill description must be a non-empty string.")

        if not isinstance(tools, list) or not tools:
            raise ValueError("A skill must contain at least one tool.")

        if not all(
            isinstance(tool, str) and tool.strip()
            for tool in tools
        ):
            raise ValueError("Skill tools must be non-empty strings.")

        if len(tools) != len(set(tools)):
            raise ValueError("A skill cannot contain duplicate tools.")

        if not isinstance(instructions, str):
            raise ValueError("Skill instructions must be a string.")

        self.name = name.strip()
        self.description = description.strip()
        self.tools = list(tools)
        self.instructions = instructions.strip()

    def to_dict(self):

        return {
            "name": self.name,
            "description": self.description,
            "tools": self.tools.copy(),
            "instructions": self.instructions
        }
