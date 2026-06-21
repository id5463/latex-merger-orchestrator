from __future__ import annotations

import tempfile
from pathlib import Path

from core.skills import Skill, load_skills, get_skill_system_prompt, match_skills


def test_skill_from_md():
    content = """---
name: test-skill
description: A test skill for testing
---

# Test Instructions
Do the thing.
"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        f.write(content)
        path = Path(f.name)
    try:
        skill = Skill.from_skill_md(path)
        assert skill is not None
        assert skill.name == "test-skill"
        assert "Do the thing" in skill.content
    finally:
        path.unlink()


def test_load_skills(tmp_path):
    d = tmp_path / "myskills"
    d.mkdir()
    skill_dir = d / "example-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("""---
name: example-skill
description: An example skill
---

# Example
Instructions here.
""")
    skills = load_skills([str(d)])
    assert "myskills" in skills
    assert len(skills["myskills"]) == 1
    assert skills["myskills"][0].name == "example-skill"


def test_get_skill_system_prompt():
    skill = Skill(name="test", description="testing", content="Do X then Y.")
    prompt = get_skill_system_prompt([skill])
    assert "Available Skills" in prompt
    assert "test" in prompt
    assert "Do X then Y" in prompt


def test_match_skills():
    s1 = Skill(name="web-search", description="Search the web for information", content="")
    s2 = Skill(name="python-code", description="Write Python code", content="")
    matched = match_skills("search the web for Python info", [s1, s2])
    names = [s.name for s in matched]
    assert "web-search" in names
    assert "python-code" in names
