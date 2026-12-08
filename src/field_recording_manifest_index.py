"""Field Recording Manifest Index."""
import argparse
import json
import sys
from pathlib import Path
def normalize(manifest):
    """Return identical index fields for the legacy and current formats."""
    if "type" not in manifest:
        row = dict(title=manifest["title"], place=manifest["location"], media=manifest["file"])
    elif manifest["type"] == "recording/v2":
        data = manifest["recording"]
        row = {field: data[field] for field in ("title", "place", "media")}
    else:
        raise ValueError(f"unknown type: {manifest['type']}")
    if not all(isinstance(value, str) and value for value in row.values()):
        raise ValueError("index fields must be nonempty strings")
    return row


def run(manifests):
    """Index supported manifests and keep row-level failure diagnostics."""
    records, diagnostics = [], []
    for index, manifest in enumerate(manifests, 1):
        try:
            records.append(normalize(manifest))
        except (TypeError, KeyError, ValueError) as error:
            diagnostics.append({"record": index, "error": str(error)})
    return {"records": records, "diagnostics": diagnostics}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
