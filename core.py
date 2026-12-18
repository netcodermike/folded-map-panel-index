"""Assign points to a printed map's folded panel grid."""

from bisect import bisect_left, bisect_right
from decimal import Decimal
from itertools import accumulate


def number(value, field):
    if type(value) not in (int, Decimal):
        raise ValueError(f"{field} must be a number")
    value = Decimal(value)
    if not value.is_finite() or abs(value) > 1_000_000 or value.as_tuple().exponent < -6:
        raise ValueError(f"{field} needs a magnitude at most 1000000 and up to six decimal places")
    return value


def boundaries(values, field):
    if not isinstance(values, list) or not 1 <= len(values) <= 100:
        raise ValueError(f"{field} needs from 1 to 100 dimensions")
    sizes = [number(value, field) for value in values]
    if any(size <= 0 for size in sizes):
        raise ValueError(f"{field} dimensions must be positive")
    return list(accumulate(sizes, initial=Decimal(0)))


def touching(edges, position, tolerance):
    first = max(0, bisect_left(edges, position - tolerance) - 1)
    stop = min(len(edges) - 1, bisect_right(edges, position + tolerance))
    return range(first, stop)


def analyze(data):
    columns = boundaries(data.get("column_widths"), "column_widths")
    rows = boundaries(data.get("row_heights"), "row_heights")
    count = len(columns) - 1
    order = data.get("order", "snake")
    if order not in ("snake", "row-major"):
        raise ValueError("order must be snake or row-major")
    tolerance = number(data.get("fold_tolerance", 0), "fold_tolerance")
    if tolerance < 0:
        raise ValueError("fold_tolerance must be nonnegative")
    points = data.get("references")
    if not isinstance(points, list) or not 1 <= len(points) <= 1000:
        raise ValueError("references needs from 1 to 1000 points")
    labels = set()
    results = []
    for point in points:
        if not isinstance(point, dict):
            raise ValueError("each reference must be an object")
        label = point.get("label")
        if not isinstance(label, str) or not label.strip() or len(label) > 60 or label in labels:
            raise ValueError("reference labels must be distinct nonempty strings of at most 60 characters")
        labels.add(label)
        x, y = (number(point.get(axis), axis) for axis in ("x", "y"))
        candidates = []
        if 0 <= x <= columns[-1] and 0 <= y <= rows[-1]:
            for row in touching(rows, y, tolerance):
                for col in touching(columns, x, tolerance):
                    offset = count - col if order == "snake" and row % 2 else col + 1
                    candidates.append({
                        "panel": row * count + offset, "column": col + 1, "row": row + 1,
                        "local_x": float(x - columns[col]), "local_y": float(y - rows[row]),
                        "contains_point": columns[col] <= x <= columns[col + 1] and rows[row] <= y <= rows[row + 1],
                    })
        candidates.sort(key=lambda candidate: candidate["panel"])
        status = "outside" if not candidates else "ambiguous" if len(candidates) > 1 else "assigned"
        results.append({"label": label, "x": float(x), "y": float(y), "status": status, "panels": candidates})
    return {"review_labels": [row["label"] for row in results if row["status"] != "assigned"],
            "columns": count, "rows": len(rows) - 1, "order": order,
            "width": float(columns[-1]), "height": float(rows[-1]), "references": results}


def render(report):
    rows = [f'Map {report["width"]:g} × {report["height"]:g}  |  {report["columns"]} columns × {report["rows"]} rows',
            f'Panel numbering: {report["order"]}', "",
            f'{"Reference":<18} {"Position":<20} {"Status":<13} Panels',
            "-" * 70]
    for entry in report["references"]:
        position = f'({entry["x"]:g}, {entry["y"]:g})'
        panels = ", ".join(f'P{panel["panel"]:02d}' for panel in entry["panels"]) or "--"
        rows.append(f'{entry["label"]:<18} {position:<20} {entry["status"]:<13} {panels}')
    rows.append(f'Review labels: {report["review_labels"]}')
    return "\n".join(rows)
