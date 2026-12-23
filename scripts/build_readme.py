"""Writes the contents and the tool list in README.md from the toolbox/ and education/ folders.

Run it after changing a tool: python scripts/build_readme.py
With --check it changes nothing, and fails if the README is out of date. The tests do this.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from app import toolbox  # noqa: E402

README = ROOT / "README.md"


def tool(t: dict) -> str:
    label = "" if t["access"] == "free" else f" {t['access']}" if t["access"].startswith("(") else f" ({t['access']})"
    return f"- **[{t['name']}]({t['url']})**{label}: {t['note']}. Use it to {t['use']}."


def tools() -> str:
    lines = []
    for area in toolbox.load()["areas"]:
        lines += [f"## {area['title']}", "", area["note"], ""]
        for page in area["categories"]:
            lines += [f"### {page['title']}", "", page["note"], ""]
            lines += [f"> {page['caution']}", ""] if page["caution"] else []
            for group in page["groups"]:
                lines += [f"#### {group['title']}", "", *map(tool, group["tools"]), ""]
            lines += ["[Back to contents](#contents)", ""]
    return "\n".join(lines).strip()


def contents(headings: dict) -> str:
    """One line for each category, with its sub-categories. `headings` maps (area, category, group) to the link GitHub gives it."""
    lines = []
    for area in toolbox.load()["areas"]:
        count = sum(len(group["tools"]) for page in area["categories"] for group in page["groups"])
        lines.append(f"- **[{area['title']}](#{headings[area['title'],]})**, {count} tools: {area['note']}")
        for page in area["categories"]:
            groups = ", ".join(f"[{g['title']}](#{headings[area['title'], page['title'], g['title']]})" for g in page["groups"])
            lines.append(f"  - [{page['title']}](#{headings[area['title'], page['title']]}): {groups}")
    paths = ", ".join(f"[{page['title']}](education/{page['slug']}.md)" for page in toolbox.load()["education"])
    return "\n".join([*lines, f"- **[Education](#education)**: {paths}"])


def education() -> str:
    return "\n".join(f"- **[{page['title']}](education/{page['slug']}.md)**: {page['note']} "
                     + ", ".join(f"[{g['title']}](education/{page['slug']}.md#{g['slug']})" for g in page["groups"]) + "."
                     for page in toolbox.load()["education"])


def anchors(text: str) -> dict:
    """GitHub numbers repeated headings (sanctions, sanctions-1), so count them in the order they appear."""
    seen, found, path = {}, {}, []
    for marks, title in re.findall(r"^(#{1,4}) (.+)$", re.sub(r"```.*?```", "", text, flags=re.S), re.M):
        slug, level = toolbox.slug(title), len(marks) - 2
        found[tuple([*path[:level], title])] = slug + (f"-{seen[slug]}" if slug in seen else "")
        path = [*path[:level], title]
        seen[slug] = seen.get(slug, 0) + 1
    return found


def fill(text: str, name: str, body: str) -> str:
    start, end = f"<!-- {name}: written by scripts/build_readme.py -->", f"<!-- end of {name} -->"
    before, rest = text.split(start)
    return f"{before}{start}\n\n{body}\n\n{end}{rest.split(end)[1]}"


def build(text: str) -> str:
    text = fill(fill(text, "tools", tools()), "education", education())
    return fill(text, "contents", contents(anchors(text)))


if __name__ == "__main__":
    old = README.read_text(encoding="utf-8")
    new = build(old)
    if "--check" in sys.argv:
        sys.exit("README.md is out of date. Run: python scripts/build_readme.py" if new != old else 0)
    README.write_text(new, encoding="utf-8", newline="\n")
    print("README.md is up to date.")
