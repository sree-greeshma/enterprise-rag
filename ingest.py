"""Turn UTF-8 text documents into source-traceable passages."""

import argparse
import json
from pathlib import Path


def load_passages(directory: Path) -> list[dict[str, str | int]]:
    passages = []
    for path in sorted(directory.glob("*.txt")):
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        for line_number, line in enumerate(lines, start=1):
            clean_text = line.strip()
            if clean_text:
                passages.append({
                    "source": path.name,
                    "line": line_number,
                    "text": clean_text,
                })
    return passages


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error(f"not a directory: {args.directory}")
    for passage in load_passages(args.directory):
        print(json.dumps(passage))


if __name__ == "__main__":
    main()
