# Env-Audit

Env-Audit is a lightweight, dependency-free Python CLI utility designed to scan codebases and configuration files for accidentally exposed hardcoded secrets, API keys, passwords, and tokens.

## Usage

Run the auditor against the current directory:

```bash
python main.py
```

Scan a specific project directory:

```bash
python main.py /path/to/project
```

## Running Tests

Execute the unit test suite via:

```bash
python -m unittest test_main.py
```

## Architecture Notes

- **Standard Library Only**: Built completely without external dependencies using `re`, `os`, `sys`, and `argparse`.
- **Modular Design**: Separates matching logic (`scan_content`), traversal logic (`scan_directory`), and CLI interface (`main`).
- **Safe Traversals**: Intelligently ignores common non-source directories like `.git`, `venv`, and `__pycache__`, with robust path resolution and exception handling.
