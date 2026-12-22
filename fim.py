"""File integrity monitor: detects added, modified and deleted files."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

BASELINE = Path("baseline.json").resolve()


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot(folder):
    hashes = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.resolve() == BASELINE:
            continue
        name = path.relative_to(folder).as_posix()
        try:
            hashes[name] = hash_file(path)
        except OSError:
            hashes[name] = "UNREADABLE"
    return hashes


def main():
    parser = argparse.ArgumentParser(description="File integrity monitor")
    parser.add_argument("command", choices=["init", "check"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()

    folder = args.folder.resolve()
    if not folder.is_dir():
        sys.exit(f"Not a folder: {args.folder}")

    current = snapshot(folder)
    if args.command == "init":
        BASELINE.write_text(json.dumps({"folder": str(folder), "files": current}, indent=2))
        print(f"Baseline saved: {len(current)} files")
        return

    if not BASELINE.exists():
        sys.exit("No baseline found. Run 'init' first.")
    saved = json.loads(BASELINE.read_text())
    if saved["folder"] != str(folder):
        sys.exit(f"Baseline belongs to {saved['folder']}. Run 'init' for this folder.")
    old = saved["files"]

    changes = [("ADDED", n) for n in sorted(current.keys() - old.keys())]
    changes += [("DELETED", n) for n in sorted(old.keys() - current.keys())]
    changes += [("MODIFIED", n) for n in sorted(current.keys() & old.keys()) if current[n] != old[n]]

    for kind, name in changes:
        print(f"[{kind}] {name}")
    print(f"{len(changes)} change(s) found")


if __name__ == "__main__":
    main()
