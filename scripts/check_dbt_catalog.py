"""Check the local M4 documentation against the generated PostgreSQL catalog."""
import json
from pathlib import Path

target = Path(__file__).resolve().parents[1] / "dbt/target"
manifest = json.loads((target / "manifest.json").read_bytes())
catalog = json.loads((target / "catalog.json").read_bytes())
nodes = manifest["nodes"]
tests = {key: t for key, t in nodes.items() if t["resource_type"] == "test"}
models = {key: m for key, m in nodes.items() if m["resource_type"] == "model"}
references = {**manifest["sources"], **models}
issues = []
columns = 0
for key, model in references.items():
    group = "sources" if key.startswith("source.") else "nodes"
    actual = set(catalog[group][key]["columns"])
    documented = {n for n, col in model["columns"].items() if col["description"].strip()}
    columns += len(actual)
    if not actual or actual != documented or not model["description"].strip():
        issues.append((key, sorted(actual ^ documented)))
    for parent in model["depends_on"]["nodes"] if group == "nodes" else []:
        if key not in manifest["child_map"][parent]:
            issues.append((key, parent))
baseline = sorted(t["name"] for t in tests.values() if "baseline_2025_01" in t["tags"])
print(len(models), "models,", len(manifest["sources"]), "sources,", columns, "columns,",
      len(tests), "tests,", len(tests)-len(baseline), "outside the January baseline")
print("January:", baseline)
february = [t["name"] for t in tests.values() if "baseline_2025_02" in t["tags"]]
print("February:", february)
if issues or (len(models), len(manifest["sources"]), len(tests), len(baseline), len(february)) != (11,3,79,6,1):
    raise SystemExit(f"Review catalog coverage or M4 inventory: {issues}")
if not (target / "static_index.html").stat().st_size:
    raise SystemExit("Empty static documentation")
