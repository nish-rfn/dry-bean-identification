"""Shared by explore.py, train.py, app.py and test_app.py: features, formulas, input checks."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "DryBeanDataset" / "Dry_Bean_Dataset.xlsx"
MODEL = ROOT / "model.joblib"
OUT = ROOT / "outputs"

# Measured from the bean image. The other 10 features are exact formulas of these.
MEASURED = ["Area", "Perimeter", "MajorAxisLength", "MinorAxisLength", "ConvexArea", "Extent"]
LABELS = {
    "Area": "Area", "Perimeter": "Perimeter", "MajorAxisLength": "Major axis length",
    "MinorAxisLength": "Minor axis length", "ConvexArea": "Convex area", "Extent": "Extent",
}
# All 16 model inputs, spelled and ordered as in the UCI file.
FEATURES = [
    "Area", "Perimeter", "MajorAxisLength", "MinorAxisLength", "AspectRation", "Eccentricity",
    "ConvexArea", "EquivDiameter", "Extent", "Solidity", "roundness", "Compactness",
    "ShapeFactor1", "ShapeFactor2", "ShapeFactor3", "ShapeFactor4",
]


def load_data():
    return pd.read_excel(DATA)


def derive(measured):
    """Turn the 6 measured columns into the 16-feature table the model expects."""
    d = pd.DataFrame(measured, columns=MEASURED).astype(float)
    area, major, minor = d["Area"], d["MajorAxisLength"], d["MinorAxisLength"]
    d["AspectRation"] = major / minor
    d["Eccentricity"] = np.sqrt(1 - (minor / major) ** 2)
    d["EquivDiameter"] = np.sqrt(4 * area / np.pi)
    d["Solidity"] = area / d["ConvexArea"]
    d["roundness"] = 4 * np.pi * area / d["Perimeter"] ** 2
    d["Compactness"] = d["EquivDiameter"] / major
    d["ShapeFactor1"] = major / area
    d["ShapeFactor2"] = area / major**3
    d["ShapeFactor3"] = 4 * area / (np.pi * major**2)
    d["ShapeFactor4"] = 4 * area / (np.pi * major * minor)
    return d[FEATURES]


def range_text(feature, ranges):
    """Valid range for display, rounded inwards so that every value shown is accepted."""
    low, high = ranges[feature]
    if feature == "Extent":
        return f"{np.ceil(low * 1000) / 1000:.3f} to {np.floor(high * 1000) / 1000:.3f}"
    return f"{np.ceil(low):,.0f} to {np.floor(high):,.0f}"


def in_range(feature, value, ranges):
    low, high = ranges[feature]
    return low <= value <= high


def check(values, ranges):
    """Return a list of problems with one bean's measurements; empty means safe to predict.

    ranges maps each feature to its (min, max) in the training data.
    """
    missing = [f for f in MEASURED if values.get(f) is None or not np.isfinite(values[f])]
    if missing:
        return [f"{LABELS[f]}: enter a number." for f in missing]

    problems = []
    for f in MEASURED:
        if not in_range(f, values[f], ranges):
            problems.append(f"{LABELS[f]}: {values[f]:,.10g} is outside the valid range, {range_text(f, ranges)}.")
    if values["MinorAxisLength"] > values["MajorAxisLength"]:
        problems.append("Minor axis length cannot be longer than major axis length.")
    if values["ConvexArea"] < values["Area"]:
        problems.append("Convex area cannot be smaller than area.")
    if problems:
        return problems

    # Six valid numbers can still describe an impossible bean, so check the computed features too.
    row = derive([values]).iloc[0]
    sources = {
        "AspectRation": "Major and minor axis length",
        "Solidity": "Area and convex area",
        "roundness": "Area and perimeter",
        "ShapeFactor3": "Area and major axis length",
        "ShapeFactor4": "Area, major axis length and minor axis length",
    }
    for f, source in sources.items():
        low, high = ranges[f]
        if not low <= row[f] <= high:
            problems.append(
                f"{source} do not fit together: they give {f} = {row[f]:.4f}, "
                f"but real beans in the training data have {low:.4f} to {high:.4f}."
            )
    return problems
