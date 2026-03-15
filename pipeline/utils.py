"""File I/O, progress display, and score parsing utilities."""

import re
import sys
from pathlib import Path


def save_output(path: Path, content: str) -> None:
    """Save agent output to a file."""
    path.write_text(content, encoding="utf-8")
    print(f"  -> {path.name}", file=sys.stderr)


def print_step(label: str) -> None:
    """Print a pipeline step indicator to stderr."""
    print(f"\n{'=' * 60}", file=sys.stderr)
    print(f"  {label}", file=sys.stderr)
    print(f"{'=' * 60}", file=sys.stderr)


def print_substep(label: str) -> None:
    """Print a substep indicator to stderr."""
    print(f"  [{label}]", file=sys.stderr)


def parse_score(score_text: str) -> int:
    """Extract total score from scoring agent output.

    Looks for patterns like 'Gesamtpunktzahl: 75/100' or 'Gesamt: 75'.
    Returns 0 if no score found.
    """
    patterns = [
        r"Gesamtpunktzahl[:\s]+(\d+)",
        r"Gesamtscore[:\s]+(\d+)",
        r"Gesamtergebnis[:\s]+(\d+)",
        r"Gesamt[:\s]+(\d+)\s*/\s*100",
        r"\*\*Gesamt[:\s]+(\d+)",
        r"(\d+)\s*/\s*100\s*(?:Punkte)?",
    ]
    for pattern in patterns:
        match = re.search(pattern, score_text)
        if match:
            score = int(match.group(1))
            if 0 <= score <= 100:
                return score
    return 0


def format_sections(**sections: str) -> str:
    """Format named sections into a readable context block."""
    parts = []
    for title, content in sections.items():
        display_title = title.replace("_", " ")
        parts.append(f"## {display_title}\n\n{content}")
    return "\n\n---\n\n".join(parts)
