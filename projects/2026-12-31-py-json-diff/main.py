import sys
import json
import argparse

def load_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                print(f"Error reading {filepath}: File is empty.", file=sys.stderr)
                sys.exit(1)
            return json.loads(content)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON in {filepath}: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
        sys.exit(1)

def compare_dicts(d1, d2, path=""):
    diffs = {"added": {}, "removed": {}, "modified": {}}
    if not isinstance(d1, dict) or not isinstance(d2, dict):
        if d1 != d2:
            diffs["modified"][path or "root"] = {"old": d1, "new": d2}
        return diffs

    keys1 = set(d1.keys())
    keys2 = set(d2.keys())
    
    for k in keys1 - keys2:
        full_path = f"{path}.{k}" if path else k
        diffs["removed"][full_path] = d1[k]
        
    for k in keys2 - keys1:
        full_path = f"{path}.{k}" if path else k
        diffs["added"][full_path] = d2[k]
        
    for k in keys1 & keys2:
        full_path = f"{path}.{k}" if path else k
        v1, v2 = d1[k], d2[k]
        if isinstance(v1, dict) and isinstance(v2, dict):
            sub_diffs = compare_dicts(v1, v2, full_path)
            for category in diffs:
                diffs[category].update(sub_diffs[category])
        elif v1 != v2:
            diffs["modified"][full_path] = {"old": v1, "new": v2}
            
    return diffs

def generate_report(diffs):
    report = []
    if diffs["added"]:
        report.append("=== Added Keys ===")
        for k, v in diffs["added"].items():
            report.append(f"  + {k}: {json.dumps(v)}")
    if diffs["removed"]:
        report.append("=== Removed Keys ===")
        for k, v in diffs["removed"].items():
            report.append(f"  - {k}: {json.dumps(v)}")
    if diffs["modified"]:
        report.append("=== Modified Keys ===")
        for k, v in diffs["modified"].items():
            report.append(f"  ~ {k}: {json.dumps(v['old'])} -> {json.dumps(v['new'])}")
    if not any(diffs.values()):
        report.append("No structural differences found.")
    return "\n".join(report)

def main():
    parser = argparse.ArgumentParser(description="Compare two JSON files structurally.")
    parser.add_argument("file1", help="Path to the original JSON file")
    parser.add_argument("file2", help="Path to the modified JSON file")
    args = parser.parse_args()
    
    d1 = load_json(args.file1)
    d2 = load_json(args.file2)
    diffs = compare_dicts(d1, d2)
    print(generate_report(diffs))

if __name__ == "__main__":
    main()
