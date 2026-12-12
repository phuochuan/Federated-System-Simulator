"""Inventory local research data without reading or changing file contents."""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import gzip
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parents[1]
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
OUTPUT = ROOT / "docs" / "data-inventory"
OUTPUT.mkdir(exist_ok=True)
MANIFEST = OUTPUT / f"research-files-{STAMP}.jsonl.gz"
SUMMARY = OUTPUT / f"research-summary-{STAMP}.json"
SCANNED = ("artifacts", "results")


def main():
    groups = defaultdict(lambda: {"files": 0, "bytes": 0})
    extensions = Counter()
    largest = []
    errors = []
    total_files = total_bytes = 0

    def onerror(error):
        errors.append(str(error))

    with gzip.open(MANIFEST, "wt", encoding="utf-8", compresslevel=6) as manifest:
        for root_name in SCANNED:
            for directory, _, filenames in os.walk(ROOT / root_name, onerror=onerror):
                for name in filenames:
                    path = Path(directory) / name
                    relative = path.relative_to(ROOT).as_posix()
                    try:
                        stat = path.stat()
                    except OSError as error:
                        errors.append(f"{relative}: {error}")
                        continue
                    row = {"path": relative, "bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns}
                    manifest.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
                    total_files += 1
                    total_bytes += stat.st_size
                    parts = Path(relative).parts
                    group = "/".join(parts[:2]) if len(parts) > 2 else parts[0] + "/(root)"
                    groups[group]["files"] += 1
                    groups[group]["bytes"] += stat.st_size
                    extensions[path.suffix.lower() or "(none)"] += 1
                    if len(largest) < 30:
                        largest.append(row)
                        largest.sort(key=lambda item: item["bytes"])
                    elif stat.st_size > largest[0]["bytes"]:
                        largest[0] = row
                        largest.sort(key=lambda item: item["bytes"])

    digest = hashlib.sha256()
    with MANIFEST.open("rb") as input_file:
        for chunk in iter(lambda: input_file.read(1024 * 1024), b""):
            digest.update(chunk)
    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "root": str(ROOT),
        "scanned": list(SCANNED),
        "manifest": MANIFEST.name,
        "manifest_sha256": digest.hexdigest(),
        "manifest_bytes": MANIFEST.stat().st_size,
        "files": total_files,
        "bytes": total_bytes,
        "groups": dict(sorted(groups.items(), key=lambda item: item[1]["bytes"], reverse=True)),
        "extensions_by_file_count": dict(extensions.most_common(30)),
        "largest_files": sorted(largest, key=lambda item: item["bytes"], reverse=True),
        "scan_errors": errors,
        "note": "Metadata inventory only; does not preserve file contents or verify their checksums.",
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"summary": str(SUMMARY), "manifest": str(MANIFEST), "files": total_files, "bytes": total_bytes, "errors": len(errors)}))


if __name__ == "__main__":
    main()
