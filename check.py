"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze
from decimal import Decimal

assert [item["status"] for item in report["references"]] == ["assigned", "ambiguous", "ambiguous", "assigned", "outside"]
assert [[p["panel"] for p in item["panels"]] for item in report["references"]] == [[1], [1, 2, 5, 6], [4, 5], [4], []]
assert report["references"][2]["panels"][0]["local_x"] == 0.1
assert report["references"][2]["panels"][1]["contains_point"] is False
edge = {"column_widths": [Decimal("0.1"), Decimal("0.2")], "row_heights": [1, 2],
        "references": [{"label": "crossing", "x": Decimal("0.1"), "y": 1}]}
exact = analyze(edge)
assert [p["panel"] for p in exact["references"][0]["panels"]] == [1, 2, 3, 4]
assert exact["width"] == 0.3 and all(p["contains_point"] for p in exact["references"][0]["panels"])
row_major = analyze({**edge, "order": "row-major"})
assert row_major["references"][0]["panels"][2]["column"] == 1
rejects({"column_widths": [0], "row_heights": [2], "references": [{"label": "A", "x": 0, "y": 0}]})
rejects({"column_widths": [1], "row_heights": [2], "references": [{"label": "A", "x": 0, "y": True}]})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'references': [{'label': 'Fold', 'x': 50, 'y': 10}, {'label': 'Away', 'x': -1, 'y': 5}]})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Review labels:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["review_labels"] == ['Fold', 'Away'], actual

    data.update({'column_widths': [0]})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("review_labels and input validation passed.")
