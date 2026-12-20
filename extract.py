"""Extract only page geometry and a closed set of visual types from a PBIR report."""
import argparse
import json
from pathlib import Path

TYPES = {
    "card": "KPI card",
    "textbox": "Text",
    "slicer": "Filter",
    "pivotTable": "Matrix",
    "tableEx": "Table",
    "clusteredBarChart": "Bar chart",
    "clusteredColumnChart": "Column chart",
    "lineChart": "Line chart",
    "scatterChart": "Scatter plot",
}


def read(path):
    if path.is_symlink() or path.stat().st_size > 8_000_000:
        raise ValueError("Expected a local report definition file under 8 MB")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def geometry(page, visuals):
    width, height = page["width"], page["height"]
    if not all(type(x) in (int, float) and 0 < x <= 10000 for x in (width, height)):
        raise ValueError("Invalid page size")
    result = []
    for item in visuals:
        position = item["position"]
        box = [position[key] for key in ("x", "y", "width", "height")]
        if any(type(x) not in (int, float) or not 0 <= x <= 10000 for x in box):
            raise ValueError("Invalid position")
        x, y, w, h = box
        if not w or not h or x + w > width or y + h > height:
            raise ValueError("Visual outside canvas")
        kind = item["visual"]["visualType"]
        if kind not in TYPES:
            raise ValueError("Unreviewed visual type")
        result.append([TYPES[kind], *box])
    if not result:
        raise ValueError("Empty page")
    return dict(width=width, height=height, boxes=sorted(result, key=lambda x: (x[2], x[1], x[0])))


def extract(root):
    root = root.resolve(strict=True)
    ids = read(root / "pages.json")["pageOrder"]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Empty or duplicated page list")
    result = []
    for key in ids:
        if not key.isascii() or not key.isalnum():
            raise ValueError("Unexpected page identifier")
        folder = root / key
        if folder.is_symlink() or (folder / "visuals").is_symlink():
            raise ValueError("Indirect page path")
        visuals = []
        for path in (folder / "visuals").glob("*/visual.json"):
            if path.parent.is_symlink():
                raise ValueError("Indirect visual path")
            visuals.append(read(path))
        result.append(geometry(read(folder / "page.json"), visuals))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", type=Path, help="Path to the PBIR definition/pages directory")
    print(json.dumps(extract(parser.parse_args().pages), indent=2, allow_nan=False))
