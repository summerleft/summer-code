import re
from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class Skill:
    name: str
    frontmatter: Dict[str, str]
    content: str


# Regex to parse YAML frontmatter
FRONTMATTER_RE = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.DOTALL)


def parse_skill_file(skill_path: Path) -> Optional[Skill]:
    """
    Parse a SKILL.md file with YAML frontmatter.

    Args:
        skill_path: Path to the SKILL.md file

    Returns:
        Skill object or None if parsing failed
    """
    if not skill_path.exists():
        return None

    try:
        content = skill_path.read_text(encoding="utf-8")
    except Exception:
        return None

    # Parse YAML frontmatter
    frontmatter = {}
    match = FRONTMATTER_RE.match(content)
    if match:
        yaml_content = match.group(1)
        content = content[match.end():]

        # Simple YAML parsing (just key-value pairs, no nested structures)
        for line in yaml_content.split("\n"):
            line = line.strip()
            if not line or ":" not in line:
                continue
            key, value = line.split(":", 1)
            frontmatter[key.strip()] = value.strip()

    return Skill(
        name=skill_path.parent.name,
        frontmatter=frontmatter,
        content=content.strip()
    )


def load_skill(skill_name: str) -> Optional[str]:
    """
    Load a skill by name.

    Args:
        skill_name: Name of the skill to load

    Returns:
        Skill content as string, or None if skill not found
    """
    from config import WORKDIR
    skill_path = WORKDIR / "skills" / skill_name / "SKILL.md"
    skill = parse_skill_file(skill_path)

    if skill is None:
        return None

    # Format skill for LLM consumption
    lines = [f"# Skill: {skill.name}"]
    if skill.frontmatter:
        lines.append("")
        lines.append("## Metadata")
        for key, value in skill.frontmatter.items():
            lines.append(f"- {key}: {value}")
    if skill.content:
        lines.append("")
        lines.append("## Content")
        lines.append(skill.content)

    return "\n".join(lines)


def list_skills() -> list[str]:
    """List all available skills."""
    from config import WORKDIR
    skills_dir = WORKDIR / "skills"
    if not skills_dir.exists():
        return []

    skill_names = []
    for item in skills_dir.iterdir():
        if item.is_dir() and (item / "SKILL.md").exists():
            skill_names.append(item.name)

    return sorted(skill_names)
