"""Simulate a beacon-control match and export an offline decision replay."""

import argparse
import json
from pathlib import Path

from arena import run


ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--turns", type=int, default=48)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print the full match")
    output.add_argument("--html", type=Path, help="save an interactive offline replay")
    args = parser.parse_args()
    try:
        result = run(args.seed, args.turns)
        if args.html:
            template = (ROOT / "replay.html").read_text(encoding="utf-8")
            payload = json.dumps(result, separators=(",", ":")).replace("<", "\\u003c")
            args.html.write_text(template.replace("__RUN_DATA__", payload, 1), encoding="utf-8")
            print(f"Replay written to {args.html}")
        else:
            summary = {"winner": result["winner"], "score": result["frames"][-1]["score"]}
            print(json.dumps(result if args.json else summary, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"beacon-crew: {error}\n")


if __name__ == "__main__":
    main()
