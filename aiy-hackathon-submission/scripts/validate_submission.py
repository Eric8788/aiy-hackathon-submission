#!/usr/bin/env python3
"""Read-only local audit for an AIY Hackathon 2026 GitHub submission."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple


REPO_NAME_RE = re.compile(
    r"^aiy202608-(md|hd|ad)\d{4}-[a-z0-9]+(?:-[a-z0-9]+)*$"
)

SKIP_DIRS = {
    ".git",
    ".next",
    ".venv",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "vendor",
}

TEXT_EXTENSIONS = {
    "",
    ".c",
    ".conf",
    ".cpp",
    ".css",
    ".env",
    ".example",
    ".go",
    ".h",
    ".html",
    ".ini",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".kt",
    ".lock",
    ".md",
    ".mjs",
    ".php",
    ".properties",
    ".py",
    ".rb",
    ".rs",
    ".scss",
    ".sh",
    ".sql",
    ".swift",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}

STRONG_SECRET_PATTERNS: Sequence[Tuple[str, re.Pattern[str]]] = (
    (
        "private-key",
        re.compile(
            r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----"
        ),
    ),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("openai-style-key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("stripe-live-key", re.compile(r"\b[rs]k_live_[0-9A-Za-z]{16,}\b")),
    (
        "authorization-bearer",
        re.compile(r"(?i)authorization\s*[:=]\s*[\"']?bearer\s+[A-Za-z0-9._~-]{20,}"),
    ),
)

GENERIC_ASSIGNMENT_RE = re.compile(
    r"(?i)\b(api[_-]?key|client[_-]?secret|secret|token|password|passwd)\b"
    r"\s*[:=]\s*[\"']([^\"'\r\n]{8,})[\"']"
)

SAFE_VALUE_MARKERS = (
    "${",
    "{{",
    "change-me",
    "changeme",
    "dummy",
    "example",
    "placeholder",
    "process.env",
    "redacted",
    "replace-me",
    "replace_with",
    "test-only",
    "your-",
    "your_",
)

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_: ,.\-/]+\}\}")

OFFICIAL_TEMPLATE_MARKERS = (
    "[项目名称]",
    "[一句话简介",
    "[Coze · 智能体方向]",
    "[队名]",
    "[HD0001]",
    "[姓名]",
    "[真实负责",
    "[核心功能一]",
    "[核心功能二]",
    "[放置真实截图",
    "[实际使用的平台",
    "[经过实际验证的安装命令]",
    "[经过实际验证的启动命令]",
    "[真实且合理的下一步]",
    "[真正参与的队员姓名]",
)

REMOTE_CREDENTIAL_RE = re.compile(r"(?i)^(https?://)[^/@\s]+@")
REMOTE_QUERY_SECRET_RE = re.compile(
    r"(?i)([?&](?:access_token|api_key|key|password|secret|token)=)[^&#\s]+"
)

README_SECTION_GROUPS: Sequence[Tuple[str, Sequence[str]]] = (
    ("team", ("团队分工", "team", "contributors")),
    ("features", ("它能做什么", "功能", "features", "what it does")),
    ("demo", ("演示", "demo")),
    ("technology", ("技术", "tech stack", "tools")),
    ("run", ("怎么跑起来", "运行", "getting started", "installation", "run")),
    ("future", ("后续计划", "roadmap", "future")),
    ("license", ("版权与许可", "license")),
)


@dataclass
class Check:
    name: str
    status: str
    evidence: str


def run(command: Sequence[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=str(cwd),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


def one_line(value: str) -> str:
    return " ".join(value.replace("|", "\\|").split())


def locate_git_root(path: Path) -> Optional[Path]:
    result = run(("git", "rev-parse", "--show-toplevel"), path)
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip()).resolve()


def parse_remote_name(remote_url: str) -> Optional[str]:
    value = remote_url.strip().rstrip("/")
    if not value:
        return None
    tail = value.rsplit("/", 1)[-1]
    if ":" in tail and "/" not in value:
        tail = tail.rsplit(":", 1)[-1]
    if value.startswith("git@") and ":" in value:
        tail = value.rsplit(":", 1)[-1].rsplit("/", 1)[-1]
    return tail[:-4] if tail.endswith(".git") else tail


def inspect_remote_url(remote_url: str) -> Tuple[str, bool, bool]:
    has_embedded_credential = bool(
        REMOTE_CREDENTIAL_RE.search(remote_url)
        or REMOTE_QUERY_SECRET_RE.search(remote_url)
    )
    sanitized = REMOTE_CREDENTIAL_RE.sub(r"\1<credentials-redacted>@", remote_url)
    sanitized = REMOTE_QUERY_SECRET_RE.sub(r"\1<redacted>", sanitized)
    is_github = bool(
        re.match(
            r"(?i)^(?:https?://(?:[^/@\s]+@)?|ssh://git@|git@)github\.com[:/]",
            remote_url,
        )
    )
    return sanitized, has_embedded_credential, is_github


def find_root_file(root: Path, names: Iterable[str]) -> Optional[Path]:
    by_lower = {item.name.lower(): item for item in root.iterdir() if item.is_file()}
    for name in names:
        match = by_lower.get(name.lower())
        if match:
            return match
    return None


def listed_files(root: Path) -> List[Path]:
    result = run(
        ("git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"),
        root,
    )
    if result.returncode != 0:
        return []
    output: List[Path] = []
    for raw in result.stdout.split("\0"):
        if not raw:
            continue
        relative = Path(raw)
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        output.append(relative)
    return output


def is_text_candidate(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTENSIONS or path.name.startswith(".env")


def read_text(path: Path, limit: int = 2_000_000) -> Optional[str]:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) > limit or b"\x00" in data:
        return None
    return data.decode("utf-8", errors="replace")


def scan_current_files(root: Path, files: Sequence[Path]) -> Tuple[List[str], List[str]]:
    strong: List[str] = []
    review: List[str] = []
    for relative in files:
        if not is_text_candidate(relative):
            continue
        content = read_text(root / relative)
        if content is None:
            continue
        for line_number, line in enumerate(content.splitlines(), start=1):
            for label, pattern in STRONG_SECRET_PATTERNS:
                if pattern.search(line):
                    strong.append(f"{relative}:{line_number} ({label})")
            for match in GENERIC_ASSIGNMENT_RE.finditer(line):
                value = match.group(2).strip().lower()
                if any(marker in value for marker in SAFE_VALUE_MARKERS):
                    continue
                review.append(f"{relative}:{line_number} ({match.group(1)})")
    return sorted(set(strong)), sorted(set(review))


def scan_git_history(root: Path) -> List[str]:
    command = (
        "git",
        "log",
        "--all",
        "--format=__AIY_COMMIT__%H",
        "--patch",
        "--no-color",
        "--no-ext-diff",
        "--unified=0",
    )
    process = subprocess.Popen(
        command,
        cwd=str(root),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        errors="replace",
    )
    findings: List[str] = []
    commit = "unknown"
    file_path = "unknown"
    assert process.stdout is not None
    for raw_line in process.stdout:
        line = raw_line.rstrip("\n")
        if line.startswith("__AIY_COMMIT__"):
            commit = line.removeprefix("__AIY_COMMIT__")[:12]
            continue
        if line.startswith("+++ b/") or line.startswith("--- a/"):
            file_path = line[6:]
            continue
        if not line.startswith(("+", "-")) or line.startswith(("+++", "---")):
            continue
        payload = line[1:]
        for label, pattern in STRONG_SECRET_PATTERNS:
            if pattern.search(payload):
                findings.append(f"commit {commit}, {file_path} ({label})")
    process.stdout.close()
    stderr = process.stderr.read() if process.stderr else ""
    return_code = process.wait()
    if return_code != 0:
        raise RuntimeError(f"git history scan failed: {stderr.strip()}")
    return sorted(set(findings))


def readme_checks(root: Path, checks: List[Check]) -> None:
    readme = find_root_file(root, ("README.md",))
    if readme is None:
        checks.append(Check("README", "BLOCKED", "Root README.md is missing"))
        return
    content = read_text(readme) or ""
    if not content.strip():
        checks.append(Check("README", "BLOCKED", "Root README.md is empty"))
        return

    placeholders = sorted(set(PLACEHOLDER_RE.findall(content)))
    placeholders.extend(
        marker for marker in OFFICIAL_TEMPLATE_MARKERS if marker in content
    )
    placeholders = sorted(set(placeholders))
    if placeholders:
        checks.append(
            Check(
                "README placeholders",
                "BLOCKED",
                f"Unresolved template placeholders: {', '.join(placeholders[:8])}",
            )
        )
    else:
        checks.append(Check("README placeholders", "PASS", "No {{...}} placeholders found"))

    lowered = content.lower()
    missing = [
        label
        for label, aliases in README_SECTION_GROUPS
        if not any(alias.lower() in lowered for alias in aliases)
    ]
    if missing:
        checks.append(
            Check(
                "README completeness",
                "REVIEW",
                f"Recommended evidence sections not detected: {', '.join(missing)}",
            )
        )
    else:
        checks.append(
            Check("README completeness", "REVIEW", "Core sections detected; claims still need manual verification")
        )

    has_media = bool(
        re.search(r"!\[[^\]]*\]\([^)]+\)", content)
        or re.search(r"(?i)https?://\S+(?:\.gif|youtube|youtu\.be|bilibili|vimeo)", content)
    )
    checks.append(
        Check(
            "README Demo media",
            "REVIEW" if has_media else "BLOCKED",
            "Demo media reference detected; open it manually"
            if has_media
            else "No screenshot, GIF, or recognizable video link detected",
        )
    )


def license_checks(root: Path, names: Sequence[str], checks: List[Check]) -> None:
    license_file = find_root_file(root, ("LICENSE", "LICENSE.md", "LICENSE.txt"))
    if license_file is None:
        checks.append(Check("MIT LICENSE", "BLOCKED", "Root LICENSE file is missing"))
        return
    content = read_text(license_file) or ""
    required_fragments = (
        "MIT License",
        "Permission is hereby granted, free of charge",
        "THE SOFTWARE IS PROVIDED \"AS IS\"",
    )
    missing = [fragment for fragment in required_fragments if fragment not in content]
    if missing or not re.search(r"Copyright \(c\) 2026\b", content):
        checks.append(Check("MIT LICENSE", "BLOCKED", "MIT text or 2026 copyright line is incomplete"))
        return
    if not names:
        checks.append(Check("MIT LICENSE names", "UNVERIFIED", "No confirmed contributor names supplied"))
        return
    absent = [name for name in names if name not in content]
    checks.append(
        Check(
            "MIT LICENSE names",
            "BLOCKED" if absent else "PASS",
            f"Confirmed names missing from LICENSE: {', '.join(absent)}"
            if absent
            else "All supplied contributor names appear in LICENSE",
        )
    )


def git_checks(root: Path, expected_name: Optional[str], checks: List[Check]) -> None:
    origin = run(("git", "remote", "get-url", "origin"), root)
    remote_url = origin.stdout.strip() if origin.returncode == 0 else ""
    sanitized_remote, embedded_credential, is_github = inspect_remote_url(remote_url)
    remote_name = parse_remote_name(remote_url) if remote_url else None
    actual_name = remote_name or root.name

    if REPO_NAME_RE.fullmatch(actual_name):
        checks.append(Check("Repository name", "PASS", f"Detected {actual_name}"))
    else:
        source = "origin" if remote_name else "directory fallback"
        checks.append(
            Check(
                "Repository name",
                "BLOCKED",
                f"Detected {actual_name} from {source}; it does not match the official pattern",
            )
        )

    if expected_name:
        if not REPO_NAME_RE.fullmatch(expected_name):
            checks.append(Check("Expected repository name", "BLOCKED", "Supplied expected name is invalid"))
        elif actual_name != expected_name:
            checks.append(
                Check(
                    "Expected repository name",
                    "BLOCKED",
                    f"Detected {actual_name}, expected {expected_name}",
                )
            )
        else:
            checks.append(Check("Expected repository name", "PASS", expected_name))
    else:
        checks.append(Check("Expected repository name", "UNVERIFIED", "No student-confirmed final name supplied"))

    if remote_url:
        checks.append(Check("Origin remote", "REVIEW", f"Configured: {sanitized_remote}"))
        checks.append(
            Check(
                "Origin remote credentials",
                "BLOCKED" if embedded_credential else "PASS",
                "Embedded credential detected and redacted"
                if embedded_credential
                else "No embedded HTTP credential detected",
            )
        )
        checks.append(
            Check(
                "Origin host",
                "PASS" if is_github else "BLOCKED",
                "GitHub remote detected"
                if is_github
                else "Final origin does not appear to use github.com",
            )
        )
    else:
        checks.append(Check("Origin remote", "BLOCKED", "No origin remote configured"))

    status = run(("git", "status", "--short", "--branch"), root)
    dirty_lines = [
        line for line in status.stdout.splitlines() if line and not line.startswith("##")
    ]
    checks.append(
        Check(
            "Git worktree",
            "REVIEW" if dirty_lines else "PASS",
            f"{len(dirty_lines)} changed/untracked path(s) require scope review"
            if dirty_lines
            else "Clean worktree",
        )
    )

    authors = run(("git", "log", "--all", "--format=%aN"), root)
    counts = Counter(name.strip() for name in authors.stdout.splitlines() if name.strip())
    if counts:
        summary = ", ".join(f"{name}: {count}" for name, count in counts.most_common())
        checks.append(Check("Commit authors", "REVIEW", summary))
    else:
        checks.append(Check("Commit authors", "BLOCKED", "No Commit history found"))


def privacy_checks(root: Path, checks: List[Check], skip_history: bool) -> None:
    files = listed_files(root)
    tracked_env = [
        str(path)
        for path in files
        if path.name.startswith(".env")
        and path.name not in {".env.example", ".env.sample", ".env.template"}
        and run(("git", "ls-files", "--error-unmatch", str(path)), root).returncode == 0
    ]
    checks.append(
        Check(
            "Tracked environment files",
            "BLOCKED" if tracked_env else "PASS",
            f"Tracked sensitive env files: {', '.join(tracked_env)}"
            if tracked_env
            else "No tracked non-example .env file detected",
        )
    )

    strong, review = scan_current_files(root, files)
    checks.append(
        Check(
            "Current-file secret scan",
            "BLOCKED" if strong else "PASS",
            "; ".join(strong[:12]) if strong else "No strong secret pattern detected",
        )
    )
    if review:
        checks.append(
            Check(
                "Credential-like assignments",
                "REVIEW",
                "; ".join(review[:12]),
            )
        )
    else:
        checks.append(Check("Credential-like assignments", "PASS", "No suspicious literal assignment detected"))

    if skip_history:
        checks.append(Check("Git-history secret scan", "UNVERIFIED", "Skipped by command-line option"))
    else:
        try:
            history = scan_git_history(root)
        except RuntimeError as error:
            checks.append(Check("Git-history secret scan", "BLOCKED", str(error)))
        else:
            checks.append(
                Check(
                    "Git-history secret scan",
                    "BLOCKED" if history else "PASS",
                    "; ".join(history[:12]) if history else "No strong secret pattern detected in patches",
                )
            )

    checks.append(
        Check(
            "Private-data review",
            "REVIEW",
            "Manually inspect screenshots, uploads, databases, logs, user records, and organizer/company materials",
        )
    )


def online_placeholders(checks: List[Check]) -> None:
    for name, evidence in (
        ("Personal-account owner", "Requires GitHub UI/API verification"),
        ("Public visibility", "Requires anonymous GitHub access verification"),
        ("Collaborators", "Requires accepted Collaborator and pending-invitation checks"),
        ("Required Topic", "Requires Topic aiy-hackathon-202608 verification"),
        ("Online Demo", "Verify only when a Demo URL is listed"),
        ("Organizer registration", "Requires current organizer entry and handoff evidence"),
    ):
        checks.append(Check(name, "UNVERIFIED", evidence))


def print_report(root: Path, checks: Sequence[Check]) -> None:
    print("# AIY Hackathon Submission Local Audit")
    print()
    print(f"Repository root: `{root}`")
    print()
    print("| Check | Status | Evidence |")
    print("|---|---|---|")
    for check in checks:
        print(f"| {one_line(check.name)} | {check.status} | {one_line(check.evidence)} |")
    print()
    counts = Counter(check.status for check in checks)
    print(
        "Summary: "
        + ", ".join(
            f"{status}={counts.get(status, 0)}"
            for status in ("PASS", "BLOCKED", "REVIEW", "UNVERIFIED")
        )
    )
    print(
        "Local audit result: BLOCKED"
        if counts.get("BLOCKED", 0)
        else "Local audit result: NO AUTOMATED BLOCKER; resolve REVIEW and UNVERIFIED items before final PASS"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read-only local AIY Hackathon 2026 GitHub submission audit"
    )
    parser.add_argument("project", nargs="?", default=".", help="Project or Git repository path")
    parser.add_argument(
        "--expected-repo-name",
        help="Student-confirmed final repository name; never guess this value",
    )
    parser.add_argument(
        "--license-name",
        action="append",
        default=[],
        help="Confirmed contributor name expected in LICENSE; repeat as needed",
    )
    parser.add_argument(
        "--skip-history",
        action="store_true",
        help="Skip Git-history scanning for a preliminary audit only",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    start = Path(args.project).expanduser().resolve()
    if not start.exists() or not start.is_dir():
        print(f"Project directory does not exist: {start}", file=sys.stderr)
        return 2
    root = locate_git_root(start)
    if root is None:
        print(f"No Git repository found at or above: {start}", file=sys.stderr)
        return 2

    checks: List[Check] = []
    git_checks(root, args.expected_repo_name, checks)
    readme_checks(root, checks)
    license_checks(root, args.license_name, checks)
    privacy_checks(root, checks, args.skip_history)
    online_placeholders(checks)
    print_report(root, checks)
    return 1 if any(check.status == "BLOCKED" for check in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())
