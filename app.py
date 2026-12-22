"""Dry Bean Variety Identification System. Start with: streamlit run app.py"""
import joblib
import pandas as pd
import streamlit as st

import beans
from bean_view import bean_view, range_track, style_page

UNSURE_BELOW = 0.80

# Unit, meaning, number format and the step of the plus and minus buttons.
FIELDS = {
    "Area": ("pixels", "Number of pixels inside the bean outline.", "%.0f", 100.0),
    "ConvexArea": ("pixels", "Pixels in the smallest convex shape around the bean. Never below area.", "%.0f", 100.0),
    "Perimeter": ("pixels", "Length of the bean outline.", "%.4f", 1.0),
    "MajorAxisLength": ("pixels", "Longest line across the bean.", "%.4f", 1.0),
    "MinorAxisLength": ("pixels", "Longest line at right angles to the major axis.", "%.4f", 1.0),
    "Extent": ("ratio", "Bean area divided by the area of its bounding box.", "%.4f", 0.01),
}

st.set_page_config(page_title="Dry Bean Variety Identification", page_icon="🫘", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load(beans.MODEL)


def fill_example():
    values = bundle["examples"].get(st.session_state.example)
    for f in beans.MEASURED:
        st.session_state[f] = values[f] if values else None
    if not values:
        st.session_state.asked = False


def clear():
    st.session_state.example = None
    fill_example()


def edited():
    st.session_state.example = None  # a changed bean is no longer the example


def ask():
    st.session_state.asked = True


if not beans.MODEL.exists():
    st.error("model.joblib was not found. Run `python train.py` once, then reload this page.")
    st.stop()
bundle = load_model()
ranges, examples = bundle["ranges"], bundle["examples"]

style_page(examples)
st.title("Dry Bean Variety Identification")
st.write(
    "Enter six measurements of one bean, taken from its image. "
    "The trained neural network then identifies which of seven varieties it is."
)
left, right = st.columns([1, 1], gap="large")

with left:
    st.pills(
        "Fill in an example bean (optional)", list(examples), key="example", on_change=fill_example,
        format_func=str.title, wrap=True, help="These beans come from the test set, so the model never saw them during training.",
    )
    columns = st.columns(2)
    values = {}
    for i, (f, (unit, meaning, number_format, step)) in enumerate(FIELDS.items()):
        with columns[i % 2]:
            values[f] = st.number_input(
                f"{beans.LABELS[f]} ({unit})", value=None, key=f, format=number_format, step=step,
                help=meaning, on_change=edited,
            )
            outside = values[f] is not None and not beans.in_range(f, values[f], ranges)
            range_track(beans.range_text(f, ranges), *ranges[f], values[f], outside)
    with st.container(horizontal=True):
        st.button("Identify variety", type="primary", on_click=ask)
        st.button("Clear all", on_click=clear)
    st.caption("The application calculates the other 10 model features from these 6.")

# After the first click the answer follows the values on screen, so it can never be out of date.
probabilities = None
with right:
    with st.container(key="panel"):
        with st.container(key="result"):
            problems = beans.check(values, ranges) if st.session_state.get("asked") else None
            if problems is None:
                st.subheader("No bean identified yet")
                st.write("Fill in the six measurements or pick an example bean, then click **Identify variety**.")
            elif problems:
                st.error("Please correct the following:\n\n" + "\n".join(f"- {p}" for p in problems))
            else:
                features = beans.derive([values])
                probabilities = pd.Series(
                    bundle["pipeline"].predict_proba(features)[0], index=bundle["encoder"].classes_
                ).sort_values(ascending=False)
                winner, runner_up = probabilities.index[:2]
                st.metric("Predicted variety", winner.title())
                if probabilities[winner] >= UNSURE_BELOW:
                    st.success(f"The model gives {winner.title()} a probability of {probabilities[winner]:.1%}.")
                else:
                    st.warning(
                        f"The model is unsure. It gives {winner.title()} {probabilities[winner]:.1%} "
                        f"and {runner_up.title()} {probabilities[runner_up]:.1%}. "
                        "Check the measurements or inspect the bean by eye."
                    )

        bean_view(values, examples, probabilities)
        st.caption("Point at a variety to compare its typical outline with your bean.")

    if probabilities is not None:
        with st.expander("Exact numbers"):
            st.dataframe(
                pd.DataFrame({"Variety": probabilities.index.str.title(), "Probability": probabilities.values * 100}),
                hide_index=True,
                column_config={"Probability": st.column_config.NumberColumn(format="%.2f%%")},
            )
            st.write("The 16 values sent to the model")
            st.dataframe(
                pd.DataFrame({
                    "Feature": features.columns,
                    "Value": [f"{v:,.6g}" for v in features.iloc[0]],
                    "Source": ["Entered" if f in beans.MEASURED else "Calculated" for f in features.columns],
                }),
                hide_index=True,
            )
        st.caption(
            f"On {bundle['test_size']:,} beans kept out of training, "
            f"the model was right {bundle['test_accuracy']:.1%} of the time."
        )
