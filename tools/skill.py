from skills import load_skill, list_skills


def run_load_skill(action: str = "load", name: str = "") -> str:
    """
    Load a skill by name or list available skills.

    Args:
        action: 'load' to load a skill, 'list' to list available skills
        name: Name of the skill to load (required for 'load' action)

    Returns:
        Skill content or list of skills
    """
    if action == "list":
        skills = list_skills()
        if not skills:
            return "No skills available"
        return "Available skills:\n" + "\n".join(f"  - {name}" for name in skills)
    elif action == "load":
        if not name:
            return "Error: 'name' is required for 'load' action"
        content = load_skill(name)
        if content is None:
            return f"Error: Skill '{name}' not found"
        return content
    else:
        return f"Error: Unknown action '{action}'. Use 'load' or 'list'."


LOAD_SKILL_TOOL = {
    "name": "load_skill",
    "description": "Load specialized knowledge by skill name, or list available skills.",
    "input_schema": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["load", "list"],
                "description": "Action to perform: 'load' to load a skill, 'list' to list available skills"
            },
            "name": {
                "type": "string",
                "description": "Name of the skill to load (required for 'load' action)"
            }
        },
        "required": ["action"],
    },
}
