#!/usr/bin/env python3
"""Validador das SKILL.md deste repo (adaptação Muse, sem API externa).

Confere frontmatter (name/description/body) e garante que nenhuma
skill referencie API externa: serviços de scraping, chaves de API ou
domínios de API externa são rejeitados.
"""
from pathlib import Path
import re
import sys

try:
    import yaml
except Exception as exc:
    print(f"Missing PyYAML: {exc}", file=sys.stderr)
    sys.exit(1)

root = Path(__file__).resolve().parents[1]
errors = []

# Termos proibidos: qualquer referência a API externa de scraping.
FORBIDDEN = [
    "scrapecreators",
    "SCRAPECREATORS_API_KEY",
    "api.scrapecreators.com",
    "scrapecreators.com",
    "x-api-key",
]

for path in sorted(root.glob("skills/*/SKILL.md")):
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(root)
    if not text.startswith("---"):
        errors.append(f"{rel}: missing opening frontmatter fence")
        continue
    m = re.search(r"\n---\s*\n", text[3:])
    if not m:
        errors.append(f"{rel}: missing closing frontmatter fence")
        continue
    end = m.start() + 3
    raw = text[3:end]
    try:
        fm = yaml.safe_load(raw)
    except Exception as exc:
        errors.append(f"{rel}: invalid YAML: {exc}")
        continue
    if not isinstance(fm, dict):
        errors.append(f"{rel}: frontmatter is not a mapping")
        continue
    for key in ["name", "description"]:
        if not fm.get(key):
            errors.append(f"{rel}: missing {key}")
    if len(str(fm.get("description", ""))) > 1024:
        errors.append(f"{rel}: description is longer than 1024 chars")
    body = text[text.find("\n---", 3) + 5:].strip()
    if not body:
        errors.append(f"{rel}: empty body")
    for term in FORBIDDEN:
        if term.lower() in text.lower():
            errors.append(f"{rel}: forbidden external-API reference: {term}")

if errors:
    print("Skill validation failed:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"Validated {len(list(root.glob('skills/*/SKILL.md')))} skills")
