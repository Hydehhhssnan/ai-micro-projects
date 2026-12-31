import os
import re
import sys
import argparse

SECRET_PATTERNS = [
    (re.compile(r"api[_-]?key\s*=\s*['\"][a-zA-Z0-9_\-]{16,}['\"]", re.IGNORECASE), "Potential hardcoded API key"),
    (re.compile(r"password\s*=\s*['\"][^'\"]+['\"]", re.IGNORECASE), "Potential hardcoded password"),
    (re.compile(r"bearer\s+[a-zA-Z0-9_\-\.]{20,}", re.IGNORECASE), "Potential hardcoded Bearer token"),
    (re.compile(r"sk_live_[0-9a-zA-Z]{24,}"), "Stripe Live Secret Key")
]

def scan_content(content, filename):
    if not content:
        return []
    issues = []
    lines = content.splitlines()
    for idx, line in enumerate(lines, 1):
        for pattern, desc in SECRET_PATTERNS:
            if pattern.search(line):
                issues.append({
                    "file": filename,
                    "line": idx,
                    "description": desc,
                    "snippet": line.strip()
                })
    return issues

def scan_directory(path):
    all_issues = []
    target_path = os.path.realpath(path)
    if not os.path.exists(target_path):
        sys.stderr.write(f"Error: Path '{path}' does not exist.\n")
        return all_issues

    for root, _, files in os.walk(target_path):
        real_root = os.path.realpath(root)
        if ".git" in real_root or "venv" in real_root or "__pycache__" in real_root:
            continue
        for file in files:
            if file.endswith((".py", ".env", ".json", ".yml", ".yaml", ".txt", ".cfg", ".ini")):
                filepath = os.path.join(real_root, file)
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        all_issues.extend(scan_content(content, filepath))
                except (PermissionError, UnicodeDecodeError, OSError) as e:
                    sys.stderr.write(f"Error reading {filepath}: {e}\n")
    return all_issues

def main():
    parser = argparse.ArgumentParser(description="Env-Audit: Scan codebase for hardcoded secrets.")
    parser.add_argument("path", nargs="?", default=".", help="Path to scan (default: current directory)")
    args = parser.parse_args()

    print(f"Scanning {args.path} for security issues...")
    issues = scan_directory(args.path)

    if not issues:
        print("No issues found. Clean!")
        sys.exit(0)

    print(f"Found {len(issues)} potential security issue(s):\n")
    for issue in issues:
        print(f"[{issue['file']}:{issue['line']}] {issue['description']}")
        print(f"  > {issue['snippet']}\n")
    sys.exit(1)

if __name__ == "__main__":
    main()
