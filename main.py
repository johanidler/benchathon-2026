#!/usr/bin/env python3
"""CLI entry point for the AI Legal Case Solver Pipeline."""

import argparse
import asyncio
import sys
from pathlib import Path

from pipeline.runner import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI Legal Case Solver - Benchathon 2026",
    )
    parser.add_argument("--file", type=str, help="Path to case text file")
    parser.add_argument(
        "--case-name",
        type=str,
        default="fall_001",
        help="Name for the case folder (default: fall_001)",
    )
    parser.add_argument(
        "--max-rounds",
        type=int,
        default=3,
        help="Max refinement rounds (default: 3)",
    )
    args = parser.parse_args()

    # Read case text
    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Fehler: Datei nicht gefunden: {path}", file=sys.stderr)
            sys.exit(1)
        case_text = path.read_text(encoding="utf-8")
    else:
        print(
            "Bitte Falltext eingeben (Strg+D zum Beenden):",
            file=sys.stderr,
        )
        case_text = sys.stdin.read()

    if not case_text.strip():
        print("Fehler: Kein Falltext eingegeben.", file=sys.stderr)
        sys.exit(1)

    # Create case directory and save input
    case_dir = Path("cases") / args.case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "input.txt").write_text(case_text, encoding="utf-8")

    print(f"Fall: {args.case_name}", file=sys.stderr)
    print(f"Max Runden: {args.max_rounds}", file=sys.stderr)

    # Run pipeline
    asyncio.run(run_pipeline(case_dir, case_text, args.max_rounds))


if __name__ == "__main__":
    main()
