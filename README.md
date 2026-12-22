# File Integrity Monitor

Detects added, modified and deleted files by comparing SHA-256 hashes with a saved baseline.

## Run
    python3 fim.py init ~/test-folder
    python3 fim.py check ~/test-folder

## Limitations
- Runs on demand, not continuously.
- Anyone who can edit baseline.json can hide changes.
- Symbolic links are skipped.
