"""Chapters 3 and 4: train and compare the MLP configurations, then save the final model."""
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler

import beans
from plotstyle import BLUES, SERIES, plt

SEED = 42
JOBS = 6  # half of a 12-core machine; lower it on a smaller one

# B changes only width against A, C only depth against B, D only activation and E only learning rate against C.
CONFIGS = {
    "A": {"hidden_layer_sizes": (16,), "activation": "relu", "learning_rate_init": 0.001},
    "B": {"hidden_layer_sizes": (64,), "activation": "relu", "learning_rate_init": 0.001},
    "C": {"hidden_layer_sizes": (64, 32), "activation": "relu", "learning_rate_init": 0.001},
    "D": {"hidden_layer_sizes": (64, 32), "activation": "tanh", "learning_rate_init": 0.001},
    "E": {"hidden_layer_sizes": (64, 32), "activation": "relu", "learning_rate_init": 0.01},
}
MAX_ITER = 500


def build(config):
    # The scaler sits inside the pipeline so it only ever learns from training rows.
    return Pipeline([
        ("scaler", StandardScaler()),
        ("mlp", MLPClassifier(solver="adam", max_iter=MAX_ITER, random_state=SEED, **config)),
    ])


def split():
    data = beans.load_data().drop_duplicates()
    encoder = LabelEncoder().fit(data["Class"])
    X_train, X_test, y_train, y_test = train_test_split(
        data[beans.FEATURES], encoder.transform(data["Class"]),
        test_size=0.2, stratify=data["Class"], random_state=SEED,
    )
    return encoder, X_train, X_test, y_train, y_test


def main():
    beans.OUT.mkdir(exist_ok=True)
    encoder, X_train, X_test, y_train, y_test = split()
    print(f"Train {len(X_train)}, test {len(X_test)}")

    # The final model is picked here, on training data only. The test set is not used to choose.
    search = GridSearchCV(
        build(CONFIGS["A"]),
        [{f"mlp__{k}": [v] for k, v in c.items()} for c in CONFIGS.values()],
        scoring=["accuracy", "f1_macro"], refit=False, n_jobs=JOBS,
        cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
    ).fit(X_train, y_train)
    cv = search.cv_results_
    fitted = joblib.Parallel(n_jobs=len(CONFIGS))(
        joblib.delayed(build(c).fit)(X_train, y_train) for c in CONFIGS.values()
    )
    models = dict(zip(CONFIGS, fitted))

    rows, predictions = [], {}
    for i, (name, model) in enumerate(models.items()):
        predictions[name] = model.predict(X_test)
        precision, recall, f1, _ = precision_recall_fscore_support(y_test, predictions[name], average="macro")
        rows.append({
            "config": name, **CONFIGS[name],
            "cv_f1_mean": cv["mean_test_f1_macro"][i], "cv_f1_std": cv["std_test_f1_macro"][i],
            "cv_accuracy_mean": cv["mean_test_accuracy"][i],
            "train_accuracy": model.score(X_train, y_train),
            "test_accuracy": accuracy_score(y_test, predictions[name]),
            "test_precision": precision, "test_recall": recall, "test_f1": f1,
            "iterations": model["mlp"].n_iter_, "converged": model["mlp"].n_iter_ < MAX_ITER,
        })
    results = pd.DataFrame(rows).set_index("config")
    results.to_csv(beans.OUT / "config_comparison.csv")
    print(results.round(4).T.to_string())

    best = results["cv_f1_mean"].idxmax()
    report = classification_report(y_test, predictions[best], target_names=encoder.classes_, digits=4)
    (beans.OUT / "final_model_report.txt").write_text(f"Configuration {best}\n{report}", encoding="utf-8")
    print(f"\nFinal model: {best}\n{report}")

    # One typical held-out bean per variety, for the app's examples and the tests.
    examples = {}
    for code, variety in enumerate(encoder.classes_):
        group = X_test[y_test == code]
        distance = ((group - group.median()) / X_train.std()).pow(2).sum(axis=1)
        examples[variety] = group.loc[distance.idxmin(), beans.MEASURED].astype(float).round(4).to_dict()
    joblib.dump({
        "pipeline": models[best], "encoder": encoder, "config": best, "examples": examples,
        "ranges": {f: (float(X_train[f].min()), float(X_train[f].max())) for f in beans.FEATURES},
        "test_accuracy": float(results.loc[best, "test_accuracy"]), "test_size": len(X_test),
    }, beans.MODEL)

    draw(results, models, predictions, y_test, encoder.classes_, best)


def draw(results, models, predictions, y_test, classes, best):
    fig, ax = plt.subplots(figsize=(7, 3))
    y = range(len(results))[::-1]
    ax.errorbar(results["cv_f1_mean"], y, xerr=results["cv_f1_std"], fmt="o", color=SERIES[0], markersize=8, capsize=3)
    for position, value in zip(y, results["cv_f1_mean"]):
        ax.annotate(f"{value:.4f}", (value, position), xytext=(0, 8), textcoords="offset points", ha="center")
    ax.set_yticks(list(y), [
        f"{n}: {" + ".join(map(str, r.hidden_layer_sizes))} neurons, {r.activation}, lr {r.learning_rate_init}" for n, r in results.iterrows()
    ])
    ax.set(title="Cross-validated macro F1, mean and one standard deviation over 5 folds", ylim=(-0.5, 4.7))
    ax.grid(axis="x")
    fig.savefig(beans.OUT / "fig_config_comparison.png")

    fig, axes = plt.subplots(2, 3, figsize=(7.5, 4.6), sharex=True, sharey=True, layout="constrained")
    for ax, (name, model) in zip(axes.flat, models.items()):
        ax.plot(model["mlp"].loss_curve_, color=SERIES[0], linewidth=2)
        ax.set(title=f"Configuration {name}", ylim=(0, 0.6))
        ax.grid(axis="y")
    axes[0, 2].tick_params(labelbottom=True)
    axes[1, 2].axis("off")
    fig.supxlabel("Iteration", color="#666666", fontsize=10)
    fig.supylabel("Training loss", color="#666666", fontsize=10)
    fig.savefig(beans.OUT / "fig_loss_curves.png")

    for name in models:
        matrix = confusion_matrix(y_test, predictions[name])
        share = matrix / matrix.sum(axis=1, keepdims=True)
        fig, ax = plt.subplots(figsize=(6.5, 5.8))
        ax.imshow(share, cmap=BLUES, vmin=0, vmax=1)
        for i in range(len(classes)):
            for j in range(len(classes)):
                ax.text(j, i, matrix[i, j], ha="center", va="center", color="white" if share[i, j] > 0.5 else "#191919")
        ax.set_xticks(range(len(classes)), classes, rotation=45, ha="right")
        ax.set_yticks(range(len(classes)), classes)
        ax.set(xlabel="Predicted variety", ylabel="True variety")
        ax.set_title(f"Configuration {name}{' (final)' if name == best else ''}: test set, number of beans")
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
        fig.savefig(beans.OUT / f"fig_confusion_{name}.png")


if __name__ == "__main__":
    main()
