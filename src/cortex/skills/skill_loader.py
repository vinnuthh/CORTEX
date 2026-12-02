
from cortex.skills.skill_manager import SkillManager
from cortex.skills.mathematics import create_mathematics_skill


def create_default_skills(tool_registry):

    skill_manager = SkillManager(tool_registry)

    mathematics_skill = create_mathematics_skill()

    skill_manager.register_skill(mathematics_skill)

    return skill_manager
