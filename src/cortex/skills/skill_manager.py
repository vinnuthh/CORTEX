
from cortex.skills.skill import Skill


class SkillManager:

    def __init__(self, tool_registry):

        self.tool_registry = tool_registry
        self.skills = {}

    def register_skill(self, skill: Skill):

        if not isinstance(skill, Skill):
            raise TypeError("Expected a Skill instance.")

        if skill.name in self.skills:
            raise ValueError(
                f"Skill '{skill.name}' is already registered."
            )

        # Every skill tool must already exist in the
        # central tool registry.
        for tool_name in skill.tools:

            if not self.tool_registry.tool_exists(tool_name):
                raise ValueError(
                    f"Skill '{skill.name}' references "
                    f"unregistered tool '{tool_name}'."
                )

        self.skills[skill.name] = skill

        return True

    def get_skill(self, name):

        return self.skills.get(name)

    def skill_exists(self, name):

        return name in self.skills

    def list_skills(self):

        return self.skills.copy()

    def get_skill_description(self, name):

        skill = self.get_skill(name)

        if skill is None:
            return None

        return skill.description

    def get_available_skills(self):

        return {
            name: skill.to_dict()
            for name, skill in self.skills.items()
        }

    def get_skill_tools(self, name):

        skill = self.get_skill(name)

        if skill is None:
            return []

        return [
            tool_name
            for tool_name in skill.tools
            if self.tool_registry.tool_exists(tool_name)
        ]
