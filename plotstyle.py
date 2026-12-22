"""One look for every report figure."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
BLUES = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#cce3fd", "#338ced", "#0e3d7e"])
DIVERGING = LinearSegmentedColormap.from_list("diverging", ["#dc3c3d", "#efefef", "#257de0"])

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "text.color": INK,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#c2c2c2", "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titlelocation": "left", "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "savefig.dpi": 200, "savefig.bbox": "tight",
})
