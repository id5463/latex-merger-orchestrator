from __future__ import annotations

import re
from pathlib import Path

import yaml
from pydantic import BaseModel


class Skill(BaseModel):
    name: str
    description: str
    content: str
    path: str = ""

    @classmethod
    def from_skill_md(cls, file_path: Path) -> Skill | None:
        if not file_path.exists():
            return None
        raw = file_path.read_text(encoding="utf-8")
        frontmatter, body = _parse_frontmatter(raw)
        if not frontmatter:
            return None
        return cls(
            name=frontmatter.get("name", file_path.parent.name),
            description=frontmatter.get("description", ""),
            content=body.strip(),
            path=str(file_path.parent),
        )


def load_skills(dirs: list[str]) -> dict[str, list[Skill]]:
    skills_by_dir: dict[str, list[Skill]] = {}
    for d in dirs:
        base = Path(d).expanduser().resolve()
        if not base.exists():
            continue
        key = base.name
        loaded: list[Skill] = []
        for skill_md in base.rglob("SKILL.md"):
            skill = Skill.from_skill_md(skill_md)
            if skill:
                loaded.append(skill)
        if loaded:
            skills_by_dir[key] = loaded
    return skills_by_dir


def get_skill_system_prompt(skills: list[Skill]) -> str:
    if not skills:
        return ""
    lines = ["\n## Available Skills\n"]
    for s in skills:
        lines.append(f"- **{s.name}**: {s.description}")
    lines.append("\nWhen a task matches a skill's description, follow its instructions below.\n")
    for s in skills:
        lines.append(f"\n### Skill: {s.name}\n{s.content}")
    return "\n".join(lines)


def match_skills(task_description: str, skills: list[Skill]) -> list[Skill]:
    desc_lower = task_description.lower()
    return [s for s in skills if s.name.lower() in desc_lower or any(
        kw in desc_lower for kw in s.description.lower().split()
    )]


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)", text, re.DOTALL)
    if not m:
        return {}, text
    try:
        fm = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        fm = {}
    return fm, m.group(2)
