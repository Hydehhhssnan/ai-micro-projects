# Py-JSON-Diff

A lightweight Python CLI utility and micro-library to compare two JSON files structurally.

## Usage

Run the script directly via command line to compare two JSON files:

```bash
python main.py file1.json file2.json
```

## Architecture

- **`main.py`**: Contains recursive dictionary traversal logic, robust file I/O loading with error handling, and clean report generation.
- **`test_main.py`**: Unit tests validating added, modified, and removed keys recursively using Python's standard `unittest` and `tempfile` modules.

## Running Tests

```bash
python -m unittest test_main.py
```
