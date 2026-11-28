#!/usr/bin/env python3
"""Check that every Claude Code skill has a Codex stub, and that each stub works.

    python3 agent-tools/tests/skill_stubs.py [repo root]

For each entry in .claude/skills/ (a symlink into agent-tools/skills/ or a
workspace-local directory) with a SKILL.md:
  - .agents/skills/<name>/SKILL.md exists;
  - its frontmatter is valid YAML with `name: <name>` and a non-empty description;
  - the SKILL.md it tells Codex to read exists.
Also fails on a stub with no Claude skill behind it. Exit 1 on any failure.
`agent-tools/update.sh` writes missing stubs; run it (or copy an existing stub).
"""
import pathlib, re, sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
claude, codex = root / ".claude/skills", root / ".agents/skills"
errors = []

try:
    import yaml
    def frontmatter(text):
        return yaml.safe_load(text)
except ImportError:  # minimal fallback: one-line `key: value` pairs
    def frontmatter(text):
        out = {}
        for ln in text.splitlines():
            m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", ln)
            if not m:
                continue
            v = m.group(2)
            if v[:1] == '"':
                if not v.endswith('"') or len(v) < 2:
                    raise ValueError(f"unterminated quote in {m.group(1)}")
                v = v[1:-1]
            elif re.search(r":\s", v):
                raise ValueError(f"unquoted ': ' in {m.group(1)}")
            out[m.group(1)] = v
        return out

claude_skills = sorted(p.name for p in claude.iterdir() if (p / "SKILL.md").is_file()) if claude.is_dir() else []
codex_stubs = sorted(p.name for p in codex.iterdir() if (p / "SKILL.md").is_file()) if codex.is_dir() else []

for name in claude_skills:
    stub = codex / name / "SKILL.md"
    if not stub.is_file():
        errors.append(f"{name}: no Codex stub at .agents/skills/{name}/SKILL.md")
        continue
    text = stub.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        errors.append(f"{name}: stub has no frontmatter block")
        continue
    try:
        fm = frontmatter(m.group(1)) or {}
    except Exception as e:
        errors.append(f"{name}: stub frontmatter is not valid YAML ({str(e).splitlines()[0]})")
        continue
    if fm.get("name") != name:
        errors.append(f"{name}: stub says name: {fm.get('name')!r}")
    if not str(fm.get("description") or "").strip():
        errors.append(f"{name}: stub has no description")
    ref = re.search(r"Read `([^`]+/SKILL\.md)`", m.group(2))
    if not ref:
        errors.append(f"{name}: stub does not say which SKILL.md to read")
    elif not (root / ref.group(1)).is_file():
        errors.append(f"{name}: stub points at {ref.group(1)}, which does not exist")

for name in codex_stubs:
    if name not in claude_skills:
        errors.append(f"{name}: Codex stub with no .claude/skills/{name}")

for e in errors:
    print(f"FAIL {e}")
print(f"{len(claude_skills)} Claude skills, {len(codex_stubs)} Codex stubs, {len(errors)} problem(s)")
sys.exit(1 if errors else 0)
