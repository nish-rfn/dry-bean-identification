"""The look of app.py: page styles, the live bean drawing and the seven probability bars."""
import streamlit as st

PAGE_CSS = """
.stMainBlockContainer { max-width: 1240px; padding-top: 2.25rem; padding-bottom: 3rem; }
h1 { font-size: clamp(2.25rem, 4.6vw, 3.5rem) !important; font-weight: 600 !important; line-height: 1.05 !important; letter-spacing: -0.01em; padding-bottom: .5rem !important; }
::selection { background: #23292C; color: #FFFFFF; }
button { transition: transform 160ms cubic-bezier(.23, 1, .32, 1), background-color 160ms ease; }
button:active { transform: scale(.97); }
[data-testid="stBaseButton-primary"] { background: #BF0A26; border-color: #BF0A26; padding: .65rem 1.5rem; font-weight: 600; }
[data-testid="stBaseButton-primary"]:hover { background: #9E0820; border-color: #9E0820; }
.stButton button { min-height: 3.25rem; }
.st-key-example [role="radio"] { background: #FFFFFF; min-height: 2.5rem; }
.st-key-example [role="radio"][aria-checked="true"] { background: #23292C !important; border-color: #23292C !important; color: #FFFFFF !important; }
.st-key-example [role="radio"][aria-checked="true"] * { color: #FFFFFF; }
@media (hover: hover) { .st-key-example [role="radio"]:not([aria-checked="true"]):hover { background: #DFE3E4; border-color: #23292C; color: #23292C; } }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: #4F585C !important; opacity: 1; }
[data-testid="stNumberInputContainer"] { height: 3.25rem; }
[data-testid="stNumberInputContainer"] input { height: 100%; font-size: 1.15rem; font-variant-numeric: tabular-nums; }
.st-key-panel { background: #23292C; border-radius: 20px; padding: 1.75rem; }
.st-key-panel :is(h3, p, label) { color: #F3F4F4; }
.st-key-panel h3 { font-size: 2rem; }
.st-key-panel [data-testid="stCaptionContainer"] * { color: #C5CCCE !important; }
.st-key-panel [data-testid="stMetricValue"] { color: #FFFFFF; font: 600 4rem/1.05 Gabarito, Figtree, sans-serif; }
.st-key-panel [data-testid="stAlertContainer"] { background: #D9F2E3; }
.st-key-panel [data-testid="stAlertContainer"] :is(p, li) { color: #0D4526; }
.st-key-panel [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: #FFE9A8; }
.st-key-panel [data-testid="stAlertContentWarning"] :is(p, li) { color: #4D3800; }
.st-key-panel [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: #FBDFE3; }
.st-key-panel [data-testid="stAlertContentError"] :is(p, li) { color: #7A0619; }
.st-key-result { min-height: 9.5rem; }
.range { font-size: .875rem; white-space: nowrap; color: #4F585C; margin-top: -.6rem; font-variant-numeric: tabular-nums; }
@media (max-width: 1000px) { .range { white-space: normal; } }
.range.outside { color: #BF0A26; font-weight: 600; }
.track { position: relative; height: 4px; margin: .55rem 5px 1.1rem; border-radius: 2px; background: #C9CFD1; }
.track i { position: absolute; top: -4px; width: 12px; height: 12px; margin-left: -5.5px; border-radius: 50%; background: #23292C; }
.outside .track i { background: #BF0A26; }
.st-key-example [role="radio"]::before { content: ""; flex: none; margin-right: .5rem; border-radius: 50%; background: currentColor; }
@media (prefers-reduced-motion: reduce) { button, button:active { transition: none; transform: none; } }
"""

HTML = """
<div class="stage">
  <p class="hint"></p>
  <svg viewBox="-440 -250 880 540" role="img">
    <g class="all"></g>
    <g class="mine off">
      <circle class="bean" r="1"/>
      <path class="major" d="M-1 0H1"/><path class="minor" d="M0 -1V1"/>
      <text class="major" text-anchor="middle"></text><text class="minor"></text>
    </g>
    <circle class="typical off" r="1"/>
    <path class="scale" d="M-420 262v10h100v-10"/>
  </svg>
  <span class="unit">100 pixels</span><span class="key"></span>
</div>
<div class="bars"></div>
"""

CSS = """
:host { --out: cubic-bezier(.23, 1, .32, 1); }
.stage { position: relative; overflow: hidden; font-size: 15px; color: #C5CCCE; }
svg { display: block; width: 100%; max-height: 290px; }
svg text { font-size: 27px; fill: #F3F4F4; font-variant-numeric: tabular-nums; }
svg * { vector-effect: non-scaling-stroke; }
.bean, .typical, .major, .minor { transition: transform 240ms var(--out), opacity 160ms ease; }
.bean { fill: #8A9396; }
path.major, path.minor { stroke: #C5CCCE; stroke-width: 1.5; }
.typical { fill: none; stroke: #FF6B7D; stroke-width: 3; }
.all circle { fill: none; stroke: #9BA4A7; stroke-width: 1.25; }
.all { transition: opacity 160ms ease; }
.scale { fill: none; stroke: #C5CCCE; stroke-width: 1.5; }
g.off, .typical.off { opacity: 0; }
.mine { transition: opacity 160ms ease; }
.off *, .typical.off { transition: none; }
.unit { position: absolute; left: 12px; bottom: 26px; font-size: 13px; }
.hint { margin: 0; }
.key { position: absolute; right: 8px; bottom: 10px; color: #FF8C9A; font-weight: 600; }
.bars { margin-top: 10px; }
button { display: grid; grid-template-columns: 5.5rem 1fr 3.6rem; gap: 12px; align-items: center; width: 100%; height: 34px;
  padding: 0 8px; border: 0; border-radius: 8px; background: none; color: #F3F4F4; font: inherit; font-size: 16px; text-align: left; cursor: pointer; }
button:focus-visible { outline: 2px solid #FFFFFF; outline-offset: -2px; }
button.on { background: #353D41; }
button.top { font-weight: 700; }
.bar { height: 12px; border-radius: 6px; background: #465054; overflow: hidden; }
.bar i { display: block; height: 100%; background: #AEB7BA; transform: scaleX(0); transform-origin: left; transition: transform 240ms var(--out); }
.top .bar i { background: #FF6B7D; }
.pct { text-align: right; font-variant-numeric: tabular-nums; }
@media (prefers-reduced-motion: reduce) { .bean, .typical, .major, .minor, .bar i { transition: none; } }
@media (pointer: coarse) { button { height: 44px; } }
"""

# The drawing uses one fixed scale, so a Bombay bean always looks bigger than a Dermason bean.
JS = """
export default function ({ data, parentElement: root }) {
  const $ = (s) => root.querySelector(s);
  const size = (el, [major, minor]) => {
    el.style.transform = `scale(${major / 2}, ${minor / 2})`;
  };
  const show = (el, on) => {
    el.getBoundingClientRect(); // a hidden shape takes its new size at once, then fades in
    el.classList.toggle("off", !on);
  };
  const { axes, typical, probabilities, winner } = data;
  const names = Object.keys(typical);

  if (!$(".bars").children.length) {
    for (const name of names) {
      const ring = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      ring.setAttribute("r", 1);
      size(ring, typical[name]);
      $(".all").append(ring);
      const row = document.createElement("button");
      row.type = "button";
      row.dataset.name = name;
      row.innerHTML = '<span></span><span class="bar"><i></i></span><span class="pct"></span>';
      row.firstChild.textContent = name;
      $(".bars").append(row);
    }
  }

  const entered = axes.every((a) => a > 0);
  const drawn = entered && axes[0] <= 800 && axes[1] <= 500;
  if (drawn) {
    size($(".bean"), axes);
    const [x, y] = [axes[0] / 2, axes[1] / 2];
    $("path.major").style.transform = `translate(0, ${y + 16}px) scale(${x}, 1)`;
    $("path.minor").style.transform = `translate(${x + 16}px, 0) scale(1, ${y})`;
    $("text.major").style.transform = `translate(0, ${y + 44}px)`;
    $("text.minor").style.transform = `translate(${x + 26}px, 9px)`;
    axes.forEach((a, i) => { $(["text.major", "text.minor"][i]).textContent = Math.round(a).toLocaleString("en"); });
  }
  show($(".mine"), drawn);
  show($(".all"), !drawn);
  $("svg").setAttribute("aria-label", drawn
    ? `Bean outline, ${axes[0]} pixels long, ${axes[1]} pixels wide`
    : "Typical outlines of the seven varieties");
  $(".hint").textContent = drawn
    ? "Your bean, drawn to scale from its axis lengths in pixels"
    : entered
      ? "This bean is too large to draw. The outlines show the seven varieties."
      : "Typical size of each variety. Enter both axis lengths to draw your bean.";

  const compare = (name) => {
    if (name) size($(".typical"), typical[name]);
    show($(".typical"), Boolean(name));
    $(".key").textContent = name ? `Typical ${name}` : "";
    for (const row of $(".bars").children) row.classList.toggle("on", row.dataset.name === name);
  };
  for (const row of $(".bars").children) {
    const name = row.dataset.name, p = probabilities?.[name];
    row.classList.toggle("top", name === winner);
    row.querySelector("i").style.transform = `scaleX(${p ?? 0})`;
    row.querySelector(".pct").textContent = p == null ? "" : `${(p * 100).toFixed(1)}%`;
    row.onpointerenter = row.onfocus = row.onclick = () => compare(name);
    row.onpointerleave = row.onblur = () => compare(winner);
  }
  compare(winner);
}
"""

_component = st.components.v2.component("bean_view", html=HTML, css=CSS, js=JS)


def style_page(examples):
    """Page styles, plus a small true-to-scale bean on each example button."""
    icons = "".join(
        f'.st-key-example [role="radio"]:nth-of-type({i})::before '
        f"{{ width: {v['MajorAxisLength'] * .055:.1f}px; height: {v['MinorAxisLength'] * .055:.1f}px; }}"
        for i, v in enumerate(examples.values(), 1)
    )
    st.html(f"<style>{PAGE_CSS}{icons}</style>")


def range_track(text, low, high, value, outside):
    """The valid range under a field, with a dot where the value lies."""
    dot = ""
    if value is not None:
        dot = f'<i style="left:{min(max((value - low) / (high - low), 0), 1):.1%}"></i>'
    label = "Out of range" if outside else "Valid range"
    st.html(f'<div class="range {"outside" * outside}">{label}: {text}<div class="track">{dot}</div></div>')


def bean_view(values, examples, probabilities=None):
    """Draw the bean from its two axes and show one bar for each variety."""
    axes = ("MajorAxisLength", "MinorAxisLength")
    _component(key="bean_view", data={
        "axes": [values[a] for a in axes],
        "typical": {name.title(): [v[a] for a in axes] for name, v in examples.items()},
        "probabilities": None if probabilities is None else {k.title(): float(p) for k, p in probabilities.items()},
        "winner": None if probabilities is None else probabilities.idxmax().title(),
    })
