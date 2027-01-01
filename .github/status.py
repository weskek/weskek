"""Refresh the linked GitHub Octicons in the contributions section."""
import json
import re
import subprocess
from pathlib import Path

# SVG files from https://github.com/primer/octicons (see assets/octicons/LICENSE).
def status(kind, data):
    if kind == "pull":
        if data["merged"]:
            return "git-merge", "Merged pull request"
        if data["state"] == "closed":
            return "git-pull-request-closed", "Closed pull request"
        if data.get("draft"):
            return "git-pull-request-draft", "Draft pull request"
        return "git-pull-request", "Open pull request"
    if data["state"] == "open":
        return "issue-opened", "Open issue"
    if data.get("state_reason") == "not_planned":
        return "skip", "Issue closed as not planned"
    return "issue-closed", "Closed issue"


def refresh(match):
    repo, kind, number = match.groups()
    endpoint = "pulls" if kind == "pull" else "issues"
    raw = subprocess.check_output(["gh", "api", f"repos/{repo}/{endpoint}/{number}"])
    icon, label = status(kind, json.loads(raw))
    return (f'<a href="https://github.com/{repo}/{kind}/{number}">'
            f'<img src="./assets/octicons/{icon}.svg" width="16" height="16" '
            f'align="absmiddle" alt="{label}" title="{label}"> &nbsp;#{number}</a>')


if __name__ == "__main__":
    path = Path("README.md")
    content = path.read_text(encoding="utf-8")
    updated = re.sub(
        r'^<a href="https://github\.com/([\w.-]+/[\w.-]+)/(pull|issues)/(\d+)"><img src="\./assets/octicons/[^\n]+?</a>',
        refresh, content, flags=re.MULTILINE)
    if updated != content:
        path.write_text(updated, encoding="utf-8")
