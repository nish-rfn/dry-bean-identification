"""Run with: python -m pytest -v"""
import json
import subprocess
import sys

import joblib
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import beans
from train import CONFIGS, build, split

BUNDLE = joblib.load(beans.MODEL)
EXAMPLES = BUNDLE["examples"]
GOOD = EXAMPLES["SIRA"]


@pytest.fixture(scope="module")
def data():
    return split()


def submit(values):
    app = AppTest.from_file("app.py", default_timeout=30).run()
    for f, v in values.items():
        app.number_input(key=f).set_value(v)
    app.button[0].click().run()
    assert app.button[0].label == "Identify variety" and not app.exception
    return app


def test_calculated_features_match_the_dataset():
    data = beans.load_data()
    np.testing.assert_allclose(beans.derive(data[beans.MEASURED]), data[beans.FEATURES], rtol=1e-9)


def test_no_bean_is_in_both_train_and_test(data):
    _, X_train, X_test, _, _ = data
    assert len(X_train.merge(X_test, on=beans.FEATURES)) == 0


@pytest.mark.parametrize("variety", EXAMPLES)
def test_app_shows_the_same_answer_as_the_model(variety):
    values = EXAMPLES[variety]
    probabilities = BUNDLE["pipeline"].predict_proba(beans.derive([values]))[0]
    expected = BUNDLE["encoder"].classes_[probabilities.argmax()].title()
    app = submit(values)
    assert app.metric[0].value == expected
    table = app.dataframe[0].value
    assert len(table) == 7 and table["Variety"][0] == expected
    np.testing.assert_allclose(table["Probability"], np.sort(probabilities)[::-1] * 100)


def test_app_says_when_the_model_is_unsure(data):
    X_test = data[2]
    probabilities = BUNDLE["pipeline"].predict_proba(X_test)
    unsure = X_test[probabilities.max(axis=1) < 0.80]
    row = next(r for r in unsure[beans.MEASURED].to_dict("records") if not beans.check(r, BUNDLE["ranges"]))
    order = BUNDLE["pipeline"].predict_proba(beans.derive([row]))[0].argsort()[::-1]
    first, second = (BUNDLE["encoder"].classes_[i].title() for i in order[:2])
    app = submit(row)
    assert app.metric[0].value == first
    assert "unsure" in app.warning[0].value and first in app.warning[0].value and second in app.warning[0].value
    assert not app.success


def test_choosing_an_example_fills_the_form():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    app.pills(key="example").set_value("CALI").run()
    assert {f: app.number_input(key=f).value for f in beans.MEASURED} == EXAMPLES["CALI"]
    assert not app.metric and not app.error

    # After the first click, the answer must follow the values on screen.
    app.button[0].click().run()
    assert app.metric[0].value == "Cali"
    app.pills(key="example").set_value("BOMBAY").run()
    assert app.metric[0].value == "Bombay"
    app.number_input(key="MajorAxisLength").set_value(700.0).run()
    assert not app.metric and "do not fit together" in app.error[0].value
    assert app.pills(key="example").value is None

    next(b for b in app.button if b.label == "Clear all").click().run()
    assert all(app.number_input(key=f).value is None for f in beans.MEASURED)
    assert not app.metric and not app.error and not app.exception


@pytest.mark.parametrize("change, message", [
    ({"Area": None}, "Area: enter a number"),
    ({f: None for f in beans.MEASURED}, "Extent: enter a number"),
    ({"Perimeter": -5.0}, "outside the valid range"),
    ({"Area": 0.0}, "outside the valid range"),
    ({"Extent": 1.5}, "outside the valid range"),
    ({"Area": 9_999_999.0}, "outside the valid range"),
    ({"MajorAxisLength": 190.0, "MinorAxisLength": 250.0}, "cannot be longer"),
    ({"ConvexArea": GOOD["Area"] - 1000}, "cannot be smaller"),
    ({"MajorAxisLength": 700.0}, "do not fit together"),
    ({"Perimeter": 600.0}, "do not fit together"),
])
def test_bad_input_gets_a_clear_message_and_no_prediction(change, message):
    app = submit(GOOD | change)
    assert message in app.error[0].value
    assert not app.metric


@pytest.mark.parametrize("feature", beans.MEASURED)
def test_the_limits_shown_on_screen_are_themselves_allowed(feature):
    for limit in beans.range_text(feature, BUNDLE["ranges"]).split(" to "):
        problems = beans.check(GOOD | {feature: float(limit.replace(",", ""))}, BUNDLE["ranges"])
        assert not any("outside the valid range" in p for p in problems)


def test_most_real_unseen_beans_are_accepted(data):
    X_test = data[2]
    rejected = sum(bool(beans.check(row, BUNDLE["ranges"])) for row in X_test[beans.MEASURED].to_dict("records"))
    assert rejected / len(X_test) < 0.01


def test_saved_model_gives_the_same_answer_in_a_new_process():
    code = (
        "import joblib, beans; b = joblib.load(beans.MODEL);"
        "print(b['pipeline'].predict_proba(beans.derive(list(b['examples'].values()))).tolist())"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True, cwd=beans.ROOT).stdout
    here = BUNDLE["pipeline"].predict_proba(beans.derive(list(EXAMPLES.values())))
    assert np.array_equal(np.array(json.loads(out)), here)


def test_retraining_reproduces_the_saved_model(data):
    _, X_train, X_test, y_train, _ = data
    again = build(CONFIGS[BUNDLE["config"]]).fit(X_train, y_train)
    np.testing.assert_allclose(again.predict_proba(X_test), BUNDLE["pipeline"].predict_proba(X_test), atol=1e-6)
