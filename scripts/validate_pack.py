#!/usr/bin/env python3
"""Validate the single-master-skill package structure."""
from pathlib import Path
import re, sys
ROOT = Path(__file__).resolve().parents[1]
MASTER = "ai-game-media-studio"
EXPECTED = [
  "game-engine-engineer.md",
  "3d-rendering-engineer.md",
  "graphics-engineer.md",
  "audio-engineer.md",
  "video-processing-engineer.md",
  "human-centered-product-design.md",
  "design-quality-critic.md",
  "product-experience-engineer.md"
]
BASE = ROOT / ".claude" / "skills" / MASTER
AGENTS_BASE = ROOT / ".agents" / "skills" / MASTER
errors=[]
if not (BASE / "SKILL.md").is_file(): errors.append("Missing master SKILL.md")
text=(BASE / "SKILL.md").read_text(encoding="utf-8") if (BASE / "SKILL.md").exists() else ""
if not text.startswith("---\n") or "name: " + MASTER not in text[:500]: errors.append("Invalid or mismatched SKILL.md frontmatter")
for rel in EXPECTED:
    p=BASE / "references" / rel
    if not p.is_file(): errors.append(f"Missing reference: {rel}")
# references/INDEX.md must exist.
if not (BASE / "references" / "INDEX.md").is_file(): errors.append("Missing references/INDEX.md")
for d in ["scripts","templates","assets"]:
    if not (BASE / d).is_dir(): errors.append(f"Missing directory: {d}")
# Ensure exactly one direct skill entry exists in this package.
skills_root=ROOT/".claude"/"skills"
direct=[p.name for p in skills_root.iterdir() if p.is_dir()] if skills_root.exists() else []
if direct != [MASTER]: errors.append(f"Expected exactly one discoverable skill {MASTER}, found {direct}")
# Strict parity between .claude/skills/<master> and .agents/skills/<master>.
if AGENTS_BASE.is_dir():
    claude_files={p.relative_to(BASE) for p in BASE.rglob("*") if p.is_file()}
    agents_files={p.relative_to(AGENTS_BASE) for p in AGENTS_BASE.rglob("*") if p.is_file()}
    for rel in sorted(claude_files - agents_files):
        errors.append(f"Parity: missing in .agents/skills/{MASTER}: {rel}")
    for rel in sorted(agents_files - claude_files):
        errors.append(f"Parity: extra in .agents/skills/{MASTER}: {rel}")
    for rel in sorted(claude_files & agents_files):
        if (BASE / rel).read_bytes() != (AGENTS_BASE / rel).read_bytes():
            errors.append(f"Parity: content mismatch: {rel}")
else:
    errors.append(f"Missing agents skill directory: {AGENTS_BASE.relative_to(ROOT)}")
# Real relative Markdown link integrity across README.md, SKILL.md and references/*.md.
# Local file targets must exist; external http/https URLs and #anchor fragments are ignored.
link_re=re.compile(r"\[([^\]]*?)\]\(([^)]*?)\)")
def iter_markdown_files():
    yield ROOT / "README.md"
    yield ROOT / "README_BN.md"
    for base in [BASE, AGENTS_BASE]:
        skill=base / "SKILL.md"
        if skill.is_file():
            yield skill
        refs=base / "references"
        if refs.is_dir():
            yield from sorted(refs.glob("*.md"))
for md in iter_markdown_files():
    try:
        rel_md=md.relative_to(ROOT)
    except ValueError:
        rel_md=md
    try:
        data=md.read_text(encoding="utf-8")
    except Exception:
        continue
    for m in link_re.finditer(data):
        target=m.group(2).strip()
        if not target:
            continue
        if target.lower().startswith(("http://","https://")):
            continue
        file_part=target.split("#",1)[0]
        if not file_part:
            continue
        resolved=(md.parent / file_part).resolve()
        if not resolved.is_file():
            errors.append(f"Broken link in {rel_md}: {target} -> {resolved} not found")
# Basic secret heuristic; allow known placeholders only.
secret_patterns=[r"(?i)sk-[A-Za-z0-9]{20,}", r"(?i)gh[pousr]_[A-Za-z0-9]{20,}", r"(?i)AKIA[0-9A-Z]{16}"]
for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts and p.suffix.lower() in {".md",".json",".yaml",".yml",".py",".sh",".ps1",".toml"}:
        try: data=p.read_text(encoding="utf-8")
        except Exception: continue
        for pat in secret_patterns:
            if re.search(pat,data): errors.append(f"Possible credential pattern in {p.relative_to(ROOT)}")
if errors:
    print("VALIDATION FAILED")
    for e in errors: print("-",e)
    sys.exit(1)
print("VALIDATION PASSED")
print("Master skill:", MASTER)
print("Internal references:", len(EXPECTED))
print("Discoverable skill entries:", len(direct))
