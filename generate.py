#!/usr/bin/env python3
"""Regenerate README.md from template.md + repos.py using live GitHub stats."""
import json
import os
import urllib.request

from repos import SECTIONS

OWNER = "mturk24"


def fetch(full_name):
    req = urllib.request.Request(f"https://api.github.com/repos/{full_name}")
    req.add_header("Accept", "application/vnd.github+json")
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def fmt_stars(n):
    if n >= 1000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)


# Badge styles from https://github.com/Ileriayo/markdown-badges
BADGES = {
    "Python": "https://img.shields.io/badge/python-%233670A0?style=for-the-badge&logo=python&logoColor=ffdd54",
    "Jupyter Notebook": "https://img.shields.io/badge/jupyter-%23FA0F00.svg?style=for-the-badge&logo=jupyter&logoColor=white",
    "TypeScript": "https://img.shields.io/badge/typescript-%23007ACC.svg?style=for-the-badge&logo=typescript&logoColor=white",
    "CSS": "https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white",
    "Swift": "https://img.shields.io/badge/swift-F54A2A?style=for-the-badge&logo=swift&logoColor=white",
    "Java": "https://img.shields.io/badge/java-%23ED8B00.svg?style=for-the-badge&logo=openjdk&logoColor=white",
}

# Word joiners keep names like "cleanlab-tlm" from wrapping at the hyphen.
WJ = "\u2060"


def render_entry(entry):
    full_name = entry["repo"] if "/" in entry["repo"] else f"{OWNER}/{entry['repo']}"
    data = fetch(full_name)
    label = data["name"] if data["owner"]["login"] == OWNER else data["full_name"]
    label = label.replace("-", f"{WJ}-{WJ}").replace("/", f"{WJ}/{WJ}")
    stars = f"★{WJ} {WJ}{fmt_stars(data['stargazers_count'])}"
    lang = data.get("language")
    badge = f"![{lang}]({BADGES[lang]})" if lang in BADGES else ""
    desc = entry.get("desc") or data.get("description") or ""
    return f"| [**{label}**]({data['html_url']}) <br /> {stars} | {badge} | {desc} |"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    parts = []
    for title, entries in SECTIONS:
        parts.append(f'<h3 align="center">{title}</h3>\n')
        parts.append("| | | |")
        parts.append("|---|---|---|")
        parts.extend(render_entry(e) for e in entries)
        parts.append("")
    with open(os.path.join(here, "template.md")) as f:
        template = f.read()
    with open(os.path.join(here, "README.md"), "w") as f:
        f.write(template.replace("{{ repos }}", "\n".join(parts).rstrip() + "\n"))


if __name__ == "__main__":
    main()
