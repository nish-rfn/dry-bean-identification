"""Chapter 2: dataset checks and exploratory figures. Writes to outputs/."""
import beans
from plotstyle import DIVERGING, SERIES, plt

raw = beans.load_data()
data = raw.drop_duplicates()
beans.OUT.mkdir(exist_ok=True)

q1, q3 = data["Area"].quantile([0.25, 0.75])
large = data[data["Area"] > q3 + 1.5 * (q3 - q1)]
bombay = (data["Class"] == "BOMBAY").sum()
summary = f"""Rows in file: {len(raw)}
Features: {len(beans.FEATURES)}, classes: {raw["Class"].nunique()}
Missing values: {raw.isna().sum().sum()}
Exact duplicate rows: {raw.duplicated().sum()} ({raw[raw.duplicated()]["Class"].value_counts().to_dict()})
Rows after removing duplicates: {len(data)}
Area outliers by the 1.5 x IQR rule: {len(large)} ({large["Class"].value_counts().to_dict()})
BOMBAY rows in total: {bombay}, so removing Area outliers would delete {(large["Class"] == "BOMBAY").sum() / bombay:.0%} of that class.
"""
(beans.OUT / "dataset_summary.txt").write_text(summary, encoding="utf-8")
print(summary)
data[beans.FEATURES].describe().T.to_csv(beans.OUT / "feature_statistics.csv")

counts = data["Class"].value_counts().sort_values()
fig, ax = plt.subplots(figsize=(7, 3.2))
bars = ax.barh(counts.index, counts, color=SERIES[0], height=0.55)
ax.bar_label(bars, fmt="{:,.0f}", padding=4)
ax.set(title="Beans per variety after removing duplicates", xticks=[])
ax.spines["bottom"].set_visible(False)
ax.tick_params(length=0)
fig.savefig(beans.OUT / "fig_class_balance.png")

order = data.groupby("Class")["Area"].median().sort_values().index
fig, axes = plt.subplots(3, 2, figsize=(7.5, 6.6), sharey=True, layout="constrained")
for ax, f in zip(axes.flat, beans.MEASURED):
    ax.boxplot(
        [data.loc[data["Class"] == c, f] for c in order], orientation="horizontal", tick_labels=order,
        patch_artist=True, widths=0.55, boxprops={"facecolor": "#cce3fd", "edgecolor": SERIES[0]},
        medianprops={"color": "#0e3d7e", "linewidth": 2}, whiskerprops={"color": SERIES[0]},
        capprops={"color": SERIES[0]}, flierprops={"marker": ".", "markersize": 2, "markeredgecolor": "#84b9f3"},
    )
    ax.set_title(f)
    ax.grid(axis="x")
    ax.ticklabel_format(axis="x", style="plain")
fig.savefig(beans.OUT / "fig_feature_distributions.png")

corr = data[beans.FEATURES].corr()
fig, ax = plt.subplots(figsize=(8.5, 7.5))
image = ax.imshow(corr, cmap=DIVERGING, vmin=-1, vmax=1)
ax.set_xticks(range(16), beans.FEATURES, rotation=45, ha="right")
ax.set_yticks(range(16), beans.FEATURES)
ax.set_title("Correlation between the 16 features")
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
fig.colorbar(image, shrink=0.8, label="Pearson correlation").outline.set_visible(False)
fig.savefig(beans.OUT / "fig_correlation.png")
