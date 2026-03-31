#!/usr/bin/env python3
"""Write human-readable issue notes for Obsidian-style vaults."""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


DEFAULT_NOTES_DIR = Path.home() / "notes" / "codex-memory"


@dataclass(frozen=True)
class NoteContent:
    title: str
    summary: str
    symptoms: str
    root_cause: str
    fix: str
    why_it_worked: str
    prevention: str
    references: list[str]
    tags: list[str]
    repo: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Capture a solved issue as a markdown note."
    )
    parser.add_argument("--title", required=True, help="Short human-readable note title.")
    parser.add_argument("--summary", required=True, help="2-4 sentence snapshot of the issue.")
    parser.add_argument("--symptoms", required=True, help="What was observed or broken.")
    parser.add_argument("--root-cause", required=True, help="What actually caused the issue.")
    parser.add_argument("--fix", required=True, help="What changed to solve it.")
    parser.add_argument(
        "--why-it-worked",
        default="",
        help="Why the chosen fix addressed the root cause.",
    )
    parser.add_argument(
        "--prevention",
        default="",
        help="How to avoid repeating the same mistake.",
    )
    parser.add_argument(
        "--reference",
        action="append",
        default=[],
        help="File path, URL, commit, or command worth preserving. Repeatable.",
    )
    parser.add_argument(
        "--tag",
        action="append",
        default=[],
        help="Tag without #. Repeatable.",
    )
    parser.add_argument(
        "--repo",
        default="",
        help="Repo or project name tied to this issue.",
    )
    parser.add_argument(
        "--dir",
        default=os.environ.get("WRITE_THIS_DOWN_DIR", str(DEFAULT_NOTES_DIR)),
        help="Root directory for saved notes.",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Print the rendered note instead of writing it to disk.",
    )
    return parser.parse_args()


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "note"


def normalize_tags(raw_tags: list[str]) -> list[str]:
    tags = []
    for tag in raw_tags:
        cleaned = tag.strip().lower().replace(" ", "-")
        cleaned = cleaned.lstrip("#")
        if cleaned and cleaned not in tags:
            tags.append(cleaned)
    return tags


def clean_block(value: str) -> str:
    return value.strip()


def bullet_list(items: list[str]) -> str:
    if not items:
        return "- None"
    return "\n".join(f"- {item.strip()}" for item in items if item.strip()) or "- None"


def render_note(content: NoteContent, created_at: datetime) -> str:
    created_iso = created_at.isoformat(timespec="seconds")
    created_date = created_at.strftime("%Y-%m-%d")
    tags_block = ", ".join(f'"{tag}"' for tag in content.tags)

    frontmatter = [
        "---",
        f'title: "{content.title.replace(chr(34), chr(39))}"',
        f"created: {created_iso}",
        f"updated: {created_iso}",
        "type: solved-issue",
        f'slug: "{slugify(content.title)}"',
        f'repo: "{content.repo.replace(chr(34), chr(39))}"' if content.repo else 'repo: ""',
        f"tags: [{tags_block}]",
        "---",
        "",
    ]

    body = [
        f"# {content.title}",
        "",
        "## Snapshot",
        clean_block(content.summary),
        "",
        "## Symptoms",
        clean_block(content.symptoms),
        "",
        "## Root Cause",
        clean_block(content.root_cause),
        "",
        "## Fix",
        clean_block(content.fix),
        "",
        "## Why It Worked",
        clean_block(content.why_it_worked) or "Spell out the mechanism, not just the result.",
        "",
        "## Prevention",
        clean_block(content.prevention) or "Add the guardrail or trigger that would save time next time.",
        "",
        "## References",
        bullet_list(content.references),
        "",
        "## Retrieval",
        f"- Date: {created_date}",
        f"- Search terms: {content.title}; {', '.join(content.tags) if content.tags else 'n/a'}",
        "",
    ]

    return "\n".join(frontmatter + body)


def write_note(rendered: str, title: str, notes_dir: Path, created_at: datetime) -> Path:
    target_dir = notes_dir / "solved-issues" / created_at.strftime("%Y") / created_at.strftime("%m")
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{created_at.strftime('%Y-%m-%d')}-{slugify(title)}.md"
    target_path = target_dir / filename
    target_path.write_text(rendered, encoding="utf-8")
    return target_path


def main() -> int:
    args = parse_args()
    created_at = datetime.now().astimezone()

    content = NoteContent(
        title=args.title.strip(),
        summary=args.summary.strip(),
        symptoms=args.symptoms.strip(),
        root_cause=args.root_cause.strip(),
        fix=args.fix.strip(),
        why_it_worked=args.why_it_worked.strip(),
        prevention=args.prevention.strip(),
        references=args.reference,
        tags=normalize_tags(args.tag),
        repo=args.repo.strip(),
    )

    rendered = render_note(content, created_at)

    if args.stdout:
        sys.stdout.write(rendered)
        if not rendered.endswith("\n"):
            sys.stdout.write("\n")
        return 0

    destination = write_note(rendered, content.title, Path(args.dir).expanduser(), created_at)
    sys.stdout.write(f"{destination}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
