#!/usr/bin/env python3
"""Validate marketplace.json, plugin manifests and SKILL.md files."""
import json, re, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
errors = []
err = errors.append
kebab = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

mp_path = root / ".claude-plugin" / "marketplace.json"
mp = json.loads(mp_path.read_text())
for k in ("name", "owner", "plugins"):
    if k not in mp:
        err(f"marketplace.json: missing '{k}'")

listed = set()
for p in mp.get("plugins", []):
    n = p.get("name", "?")
    listed.add(n)
    if not kebab.match(n):
        err(f"plugin '{n}': name must be kebab-case")
    src = p.get("source")
    if not isinstance(src, str) or not (root / src).is_dir():
        err(f"plugin '{n}': source '{src}' is not an existing directory")
        continue
    pj = root / src / ".claude-plugin" / "plugin.json"
    if not pj.is_file():
        err(f"plugin '{n}': missing {pj.relative_to(root)}")
        continue
    meta = json.loads(pj.read_text())
    if meta.get("name") != n:
        err(f"plugin '{n}': plugin.json name '{meta.get('name')}' differs")
    for k in ("description", "version"):
        if not meta.get(k):
            err(f"plugin '{n}': plugin.json missing '{k}'")

plugins_dir = root / "plugins"
for d in sorted(plugins_dir.iterdir()):
    if d.is_dir() and d.name not in listed:
        err(f"plugins/{d.name}: not listed in marketplace.json")

for skill in plugins_dir.glob("*/skills/*"):
    f = skill / "SKILL.md"
    if not f.is_file():
        err(f"{skill.relative_to(root)}: missing SKILL.md")
        continue
    m = re.match(r"^---\n(.*?)\n---\n", f.read_text(), re.S)
    if not m:
        err(f"{f.relative_to(root)}: missing frontmatter")
        continue
    fm = dict(
        l.split(":", 1) for l in m.group(1).splitlines() if ":" in l and not l.startswith(" ")
    )
    if fm.get("name", "").strip() != skill.name:
        err(f"{f.relative_to(root)}: name must equal directory '{skill.name}'")
    if not fm.get("description", "").strip():
        err(f"{f.relative_to(root)}: missing description")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("OK")
