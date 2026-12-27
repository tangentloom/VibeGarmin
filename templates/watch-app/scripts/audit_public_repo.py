"""Audit a repository for common secrets before making it public.

Checks:
  - tracked sensitive filenames (*.pem, *.key, *.der, .env, Config.mc, secrets*, access.local.md)
  - current working tree text for private keys, common token formats, literal secret assignments
  - git history file names for sensitive files (optional --history)

Usage:
    python audit_public_repo.py [path] [--history] [--patterns-file extra.txt]

Exits non-zero when any finding is reported. Placeholder values containing
"replace", "example", "your", "<", or "..." are ignored.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SENSITIVE_FILE = re.compile(
    r"(^|/)(\.env($|\.)|Config\.mc$|.*\.(pem|key|der|p12|pfx)$|secrets?($|/|\.)|access\.local\.md$|id_rsa$|id_ed25519$)",
    re.I,
)
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".iq", ".prg", ".barrel", ".zip", ".gz", ".tgz", ".pdf", ".woff", ".woff2"}

PATTERNS = {
    "private-key": re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
    "github-token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    "aws-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "slack-token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "bearer-token": re.compile(r"Bearer\s+[A-Za-z0-9._-]{24,}"),
    "literal-secret": re.compile(
        r"(?i)\b(?:BRIDGE_TOKEN|MA_TOKEN|API_KEY|APIKEY|SECRET_KEY|ACCESS_TOKEN|AUTH_TOKEN|PASSWORD)\s*[:=]\s*['\"]?([A-Za-z0-9._-]{12,})"
    ),
}
PLACEHOLDER = re.compile(r"(?i)replace|example|your|changeme|<|>|\.\.\.|redacted|placeholder|dummy|test-token|sim-token")


def _is_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER.search(value))


def scan_file(path: Path) -> list[str]:
    findings = []
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return findings
    for label, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            value = match.group(0)
            if label == "literal-secret":
                value = match.group(1)
            if _is_placeholder(value):
                continue
            line = text.count("\n", 0, match.start()) + 1
            findings.append(f"{path}:{line}: {label} ({value[:24]}...)")
    return findings


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--history", action="store_true", help="also scan git history file names")
    parser.add_argument("--patterns-file", type=Path, help="extra regex patterns, one per line")
    args = parser.parse_args()

    root = args.path.resolve()
    extra = []
    if args.patterns_file:
        extra = [line.strip() for line in args.patterns_file.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]

    findings: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        if SENSITIVE_FILE.search(rel):
            findings.append(f"tracked-sensitive-name: {rel}")
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        findings.extend(scan_file(path))
        for pattern in extra:
            for match in re.finditer(pattern, text):
                findings.append(f"{rel}: custom pattern: {match.group(0)[:24]}")

    if args.history:
        try:
            names = subprocess.run(
                ["git", "log", "--all", "--name-only", "--format="],
                cwd=root,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.splitlines()
            for name in sorted(set(n for n in names if n.strip())):
                if SENSITIVE_FILE.search(name):
                    findings.append(f"history-sensitive-name: {name}")
        except Exception as exc:
            findings.append(f"history check skipped: {exc}")

    if findings:
        print(f"Found {len(findings)} potential secret finding(s):")
        for finding in findings:
            print(" -", finding)
        sys.exit(1)
    print("No secret findings.")


if __name__ == "__main__":
    main()
