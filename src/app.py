# optional visual interface for the DockBot verification program
# run with: streamlit run app.py
# all automata and checkers are imported from the command-line program (no duplicated logic)

import pandas as pd
import streamlit as st

from investigation1 import inventory_dfa
from investigation2 import history_dfa
from reference_checkers import inventory_checker, history_checker
from verification import verify_dfa, generate_strings, MAX_LENGTH
from rejected_alternative import naive_inventory_checker


ALPHABET = {"p", "d", "c"}

# colors used in the page and the diagrams
ACCENT = "#2456ad"
ACCEPT = "#13795b"
REJECT = "#b42336"
VISITED = "#dceaff"
CURRENT = "#ffd43b"

# meaning of each state, as explained in the report
INV1_MEANING = {
    "q0": "holding 0 items",
    "q1": "holding 1 item",
    "q2": "holding 2 items",
    "q3": "holding 3 items (capacity)",
    "qD": "invalid operation (dead state)",
}

INV2_MEANING = {
    "A": "no c among the last 3 symbols",
    "B": "last symbol is c",
    "C": "2nd symbol from the end is c",
    "D": "last and 2nd from the end are c",
    "E": "3rd symbol from the end is c",
    "F": "last and 3rd from the end are c",
    "G": "2nd and 3rd from the end are c",
    "H": "last three symbols are all c",
}

INVESTIGATIONS = {
    "inv1": {
        "title": "Limited inventory validation",
        "rule": "The holding count must never go below 0 or above 3, and must end at 0.",
        "dfa": inventory_dfa,
        "checker": inventory_checker,
        "meaning": INV1_MEANING,
        "order": ["q0", "q1", "q2", "q3", "qD"],
        "examples": ["", "ccc", "pppddd", "ppcdd", "ppppdddd", "dp", "ppd"],
        "layout": "LR",
    },
    "inv2": {
        "title": "Command-history verification",
        "rule": "The third symbol from the end must be c. Strings shorter than 3 are rejected.",
        "dfa": history_dfa,
        "checker": history_checker,
        "meaning": INV2_MEANING,
        "order": ["A", "B", "C", "D", "E", "F", "G", "H"],
        "examples": ["", "cc", "cpp", "pcdd", "cccpp", "ppdc", "ccpdd"],
        "layout": "LR",
        # fixed symmetric positions (x, y) so the 8-state diagram stays readable
        "positions": {
            "A": (0, 1.2), "B": (1.5, 2.2), "E": (1.5, 0.2), "C": (3, 1.65),
            "F": (3, 0.75), "D": (4.5, 2.2), "G": (4.5, 0.2), "H": (6, 1.2),
        },
    },
}


# page theme: blue instead of Streamlit's default red (no extra config file needed)
st._config.set_option("theme.base", "light")
st._config.set_option("theme.primaryColor", ACCENT)

# page style
st.set_page_config(page_title="DockBot Verification", layout="wide")

st.markdown(f"""
<style>
    .block-container {{ padding-top: 2rem; max-width: 1250px; }}
    h1, h2, h3 {{ letter-spacing: -0.01em; }}

    .hero {{
        padding: 1.6rem 1.8rem; border-radius: 16px; margin-bottom: 1.2rem;
        background: linear-gradient(135deg, #1c2a6b 0%, {ACCENT} 100%); color: white;
    }}
    .hero h1 {{ color: white; margin: 0; font-size: 2rem; }}
    .hero p {{ color: #dbe4ff; margin: 0.35rem 0 0 0; font-size: 1rem; }}

    .card {{
        border: 1px solid #e9ecef; border-radius: 14px; padding: 1rem 1.2rem;
        background: #ffffff; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 0.8rem;
    }}
    .label {{ font-size: 0.78rem; color: #868e96; text-transform: uppercase; letter-spacing: 0.06em; }}
    .value {{ font-size: 1.35rem; font-weight: 700; margin-top: 0.15rem; }}

    .badge {{
        display: inline-block; padding: 0.25rem 0.8rem; border-radius: 999px;
        font-weight: 700; font-size: 0.95rem; color: white;
    }}
    .ok {{ background: {ACCEPT}; }}
    .no {{ background: {REJECT}; }}

    .rule {{
        border-left: 4px solid {ACCENT}; background: #f1f3ff; padding: 0.7rem 1rem;
        border-radius: 0 10px 10px 0; margin-bottom: 1rem; color: #343a40;
    }}

    .trace {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem; margin: 0.4rem 0 0.8rem 0; }}
    .chip {{
        padding: 0.3rem 0.7rem; border-radius: 10px; background: {VISITED};
        font-family: ui-monospace, Consolas, monospace; font-weight: 600; color: #1c2a6b;
    }}
    .chip.now {{ background: {CURRENT}; color: #212529; box-shadow: 0 0 0 2px #f08c00 inset; }}
    .chip.dim {{ background: #f1f3f5; color: #adb5bd; }}
    .arrow {{ color: #868e96; font-family: ui-monospace, Consolas, monospace; font-size: 0.85rem; }}
    .arrow b {{ color: {ACCENT}; }}

    .stTabs [data-baseweb="tab"] {{ font-weight: 600; }}
</style>
""", unsafe_allow_html=True)



# extra page styling
st.markdown("""
<style>
.stApp { background: #f5f7fb; color: #17263a; }
[data-testid="stHeader"] { background: #f5f7fb; }
.block-container { max-width: 1440px; padding: 2.8rem 2.2rem 2rem; }
h1,h2,h3,h4 { color: #17263a; letter-spacing: -0.025em; }
.hero { background: #101f35; border-radius: 12px; padding: 1.35rem 1.65rem; margin-bottom: 1rem; border: 1px solid #243a55; }
.hero .eyebrow { color: #9eb9d8; font-size: .69rem; letter-spacing: .13em; font-weight: 700; margin-bottom: .35rem; }
.hero h1 { color: #fff; font-size: 2.25rem; line-height: 1.08; }
.hero-sub { font-size: 1.05rem; color: #e0e9f4; margin-top: .3rem; }
.hero p { color: #b3c6dc; font-size: .83rem; margin-top: .55rem; }
.card { border: 1px solid #dce4ef; border-radius: 10px; padding: .85rem .95rem; box-shadow: none; min-height: 82px; }
.label { color: #56677d; font-size: .68rem; font-weight: 650; letter-spacing: .07em; }
.value { color: #17263a; font-size: 1.15rem; }
.badge { font-size: .76rem; padding: .28rem .55rem; border-radius: 5px; letter-spacing: .035em; }
.ok { background: #e5f4ed; color: #13795b; }
.no { background: #fcebef; color: #b42336; }
.rule { background: #eaf0fa; border-left: 3px solid #2456ad; color: #243a55; border-radius: 0 7px 7px 0; padding: .8rem 1rem; }
.chip { background: #dceaff; color: #20477f; border-radius: 5px; }
.chip.dim { background: #edf1f6; color: #64748b; }
.stTabs [data-baseweb="tab-list"] { gap: .7rem; border-bottom: 1px solid #dce4ef; }
.stTabs [data-baseweb="tab"] { font-size: .86rem; font-weight: 600; padding: .5rem .6rem; }
.stButton button { border-radius: 7px; min-height: 2.35rem; font-weight: 600; }
.stButton button[kind="secondary"] { background: #fff; border-color: #dce4ef; color: #243a55; }
[data-testid="stTextInput"] input { font-family: Consolas, monospace; }
[data-testid="stGraphVizChart"] { background: #fff; border: 1px solid #dce4ef; border-radius: 10px; padding: .75rem; }
[data-testid="stExpander"] { background: #fff; border-radius: 8px; }
[data-testid="stDataFrame"] { border-radius: 8px; }
@media (max-width: 700px) { .block-container { padding: 1rem; } .hero { padding: 1rem; } }
</style>
""", unsafe_allow_html=True)

def show_word(w):

    # display the empty string as epsilon
    return w if w else "ε"


def card(label, value_html):

    # small labelled card
    st.markdown(
        f'<div class="card"><div class="label">{label}</div>'
        f'<div class="value">{value_html}</div></div>',
        unsafe_allow_html=True,
    )


def badge(accepted):

    # green ACCEPT or red REJECT pill
    if accepted:
        return '<span class="badge ok">ACCEPT</span>'
    return '<span class="badge no">REJECT</span>'


def trace_chips(w, trace, upto):

    # the computation as state chips joined by labelled arrows
    html = '<div class="trace">'

    for i, state in enumerate(trace):

        if i > 0:
            html += f'<span class="arrow">─<b>{w[i - 1]}</b>→</span>'

        style = "now" if i == upto else ("dim" if i > upto else "")
        html += f'<span class="chip {style}">{state}</span>'

    return html + "</div>"


def dfa_diagram(dfa, order, layout, trace, upto, positions=None):

    # Graphviz drawing of the DFA with the path up to step 'upto' highlighted
    visited = set(trace[:upto + 1])
    current = trace[upto]

    # transitions taken so far (from, to)
    used = {(trace[i], trace[i + 1]) for i in range(upto)}

    # fixed positions use the neato engine, otherwise dot arranges the states
    engine = 'layout=neato; splines=true; overlap=false; sep="+12";' if positions else ""

    dot = [
        "digraph {",
        f"{engine} rankdir={layout}; bgcolor=transparent; nodesep=0.5; ranksep=0.8;",
        'node [shape=circle, fontname="Helvetica", fontsize=16, width=0.62, fixedsize=true, '
        'style=filled, fillcolor=white, color="#495057", penwidth=1.4];',
        'edge [fontname="Helvetica", fontsize=13, color="#adb5bd", fontcolor="#868e96", arrowsize=0.8];',
    ]

    # invisible start point with an arrow into the initial state
    if positions:
        x, y = positions[dfa.q0]
        dot.append(f'start [shape=point, width=0, style=invis, pos="{x - 0.9},{y}!"];')
    else:
        dot.append('start [shape=point, width=0, style=invis];')

    dot.append(f'start -> {dfa.q0} [color="#495057"];')

    for state in order:

        shape = "doublecircle" if state in dfa.F else "circle"
        fill = CURRENT if state == current else (VISITED if state in visited else "white")
        width = 2.4 if state == current else 1.4

        pos = f', pos="{positions[state][0]},{positions[state][1]}!"' if positions else ""

        outline = ACCEPT if state in dfa.F else (REJECT if state == "qD" else "#52647B")
        dot.append(f'{state} [shape={shape}, fillcolor="{fill}", color="{outline}", penwidth={width}{pos}];')

    # group symbols that go between the same two states into one edge
    edges = {}

    for state in order:
        for symbol in ["p", "d", "c"]:
            edges.setdefault((state, dfa.delta[state][symbol]), []).append(symbol)

    for (src, dst), symbols in edges.items():

        label = ", ".join(symbols)

        if (src, dst) in used:
            dot.append(
                f'{src} -> {dst} [label=" {label} ", color="{ACCENT}", '
                f'fontcolor="{ACCENT}", penwidth=2.4];'
            )
        else:
            dot.append(f'{src} -> {dst} [label=" {label} "];')

    dot.append("}")

    return "\n".join(dot)


def simulator_tab(key):

    info = INVESTIGATIONS[key]
    dfa = info["dfa"]
    input_key = f"{key}-input"

    st.markdown(f'<div class="rule"><b>{info["title"]}.</b> {info["rule"]}</div>', unsafe_allow_html=True)

    left, right = st.columns([5, 7], gap="medium")

    with left:

        st.markdown("#### Command sequence")
        # quick example buttons
        st.markdown('<div class="label">Try an example</div>', unsafe_allow_html=True)
        buttons = st.columns(4)

        for i, example in enumerate(info["examples"]):
            if buttons[i % 4].button(show_word(example), key=f"{key}-ex-{i}", width="stretch"):
                st.session_state[input_key] = example

        # input box (empty means ε)
        w = st.text_input(
            "Command log over {p, d, c}",
            key=input_key,
            placeholder="e.g. ppcdd   (leave empty for ε)",
        ).strip()

        # reject symbols outside the alphabet
        if any(symbol not in ALPHABET for symbol in w):
            st.error("Only the symbols p, d and c are allowed.")
            return

        dfa_result, trace = dfa.run(w)
        checker_result = info["checker"](w)

        # verdict cards
        c1, c2, c3 = st.columns(3)
        with c1:
            card("DFA", badge(dfa_result))
        with c2:
            card("Reference checker", badge(checker_result))
        with c3:
            agree = dfa_result == checker_result
            card("Agreement", f'<span style="color:{ACCEPT if agree else REJECT}">{"MATCH" if agree else "MISMATCH"}</span>')

        # step through the computation
        upto = len(w)

        if len(w) > 0:
            upto = st.slider("Step through the computation", 0, len(w), len(w), key=f"{key}-step-{w}")

        st.markdown(trace_chips(w, trace, upto), unsafe_allow_html=True)

        state = trace[upto]
        read = f"after reading <code>{show_word(w[:upto])}</code>"
        st.markdown(
            f"**{state}**: {info['meaning'][state]} &nbsp;<span style='color:#868e96'>({read})</span>",
            unsafe_allow_html=True,
        )

        if upto == len(w):
            verdict = "accepting" if dfa_result else "not accepting"
            st.markdown(
                f"Input <code>{show_word(w)}</code> ends in **{trace[-1]}**, which is {verdict}.",
                unsafe_allow_html=True,
            )

    with right:

        st.markdown("#### Live state diagram")
        # live diagram with the path highlighted
        st.graphviz_chart(
            dfa_diagram(dfa, info["order"], info["layout"], trace, upto, info.get("positions")),
            width="stretch",
        )
        st.caption("Blue path: transitions taken so far. Yellow: current state. Green double circle: accepting state. Red outline: dead state (when present).")

    st.markdown("#### Execution details")
    # full step table
    with st.expander("Step-by-step table"):

        steps = [[0, "–", "–", trace[0], info["meaning"][trace[0]]]]

        for i, symbol in enumerate(w):
            steps.append([i + 1, symbol, trace[i], trace[i + 1], info["meaning"][trace[i + 1]]])

        st.dataframe(
            pd.DataFrame(steps, columns=["Step", "Read", "From", "To", "Meaning of new state"]),
            hide_index=True,
            width="stretch",
        )

    # transition table as in the report
    with st.expander("Transition table"):

        rows = []

        for s in info["order"]:
            name = ("→ " if s == dfa.q0 else "") + ("* " if s in dfa.F else "") + s
            rows.append([name] + [dfa.delta[s][a] for a in ["p", "d", "c"]])

        st.dataframe(pd.DataFrame(rows, columns=["State", "p", "d", "c"]), hide_index=True, width="stretch")
        st.caption("→ initial state, * accepting state")


@st.cache_data
def run_exhaustive():

    # same verification as verification.py
    return [
        verify_dfa("Investigation 1", inventory_dfa, inventory_checker),
        verify_dfa("Investigation 2", history_dfa, history_checker),
    ]


def verification_tab():

    st.markdown(
        f'<div class="rule">Every string over {{p, d, c}} of length 0 to {MAX_LENGTH} '
        f'({sum(3 ** n for n in range(MAX_LENGTH + 1)):,} strings) is run on each DFA and on its '
        'independent reference checker, and the two answers are compared.</div>',
        unsafe_allow_html=True,
    )

    if st.button("Run exhaustive verification", type="primary"):
        st.session_state["verification_visible"] = True
    if not st.session_state.get("verification_visible", False):
        return

    with st.spinner("Testing all strings..."):
        results = run_exhaustive()

    # one row of cards per investigation
    for r in results:

        st.markdown(f"#### {r['investigation']}")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            card("Inputs tested", f"{r['total']:,}")
        with c2:
            card("Agreements", f"{r['agreements']:,}")
        with c3:
            color = ACCEPT if r["disagreements"] == 0 else REJECT
            card("Disagreements", f'<span style="color:{color}">{r["disagreements"]}</span>')
        with c4:
            card("Accepted by DFA", f"{r['accepted']:,}")

        if r["errors"]:
            st.dataframe(pd.DataFrame(r["errors"]), hide_index=True)

    if all(r["disagreements"] == 0 for r in results):
        st.success("Verification PASS: the DFAs and the independent checkers agree on every tested string.")
    else:
        st.error("Verification FAIL: see the disagreements above.")

    # accepted strings per length
    st.markdown("#### Accepted strings by length")

    lengths = list(range(MAX_LENGTH + 1))
    formula = [3 ** (n - 1) if n >= 3 else 0 for n in lengths]

    by_length = pd.DataFrame({
        "Length": lengths,
        "Inputs (3^n)": [3 ** n for n in lengths],
        "Accepted, Inv 1": results[0]["accepted_by_length"],
        "Accepted, Inv 2": results[1]["accepted_by_length"],
        "Formula 3^(n-1), Inv 2": formula,
    })

    left, right = st.columns([6, 5], gap="large")

    with left:
        st.dataframe(by_length, hide_index=True, width="stretch")

    with right:
        st.bar_chart(
            by_length.set_index("Length")[["Accepted, Inv 1", "Accepted, Inv 2"]],
            color=[ACCENT, "#f08c00"],
            stack=False,
            y_label="Accepted strings",
        )

    # independent counting-formula check for Investigation 2
    if results[1]["accepted_by_length"] == formula:
        st.success(
            f"Counting formula check PASS: Investigation 2 accepts exactly 3^(n-1) strings of each length n ≥ 3 "
            f"({sum(formula):,} in total)."
        )
    else:
        st.error("Counting formula check FAIL.")

    st.info("Finite testing supports, but does not prove, correctness for every length. "
            "General correctness comes from the proofs in the report.")


def examples_tab():

    examples = [
        ("Rama Mohamad", "Investigation 1", inventory_dfa, INV1_MEANING, "ppppdddd",
         "Exceeding the maximum inventory capacity"),
        ("Yasmine El Hariri", "Investigation 2", history_dfa, INV2_MEANING, "cccpp",
         "Several c's, but only the third symbol from the end decides"),
    ]

    columns = st.columns(2, gap="large")

    for column, (name, investigation, dfa, meaning, w, prop) in zip(columns, examples):

        result, trace = dfa.run(w)

        with column:
            st.markdown(
                f'<div class="card"><div class="label">{investigation}</div>'
                f'<div class="value">{name}</div>'
                f'<p style="margin:0.6rem 0 0.2rem 0">Input: <code>{w}</code></p>'
                f'<p style="margin:0 0 0.2rem 0">Property: {prop}</p>'
                f'{trace_chips(w, trace, len(w))}'
                f'<p style="margin:0">Final state <b>{trace[-1]}</b> ({meaning[trace[-1]]}) &nbsp; {badge(result)}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )


@st.cache_data
def find_counterexamples():

    # strings where the naive assumption and the correct DFA disagree
    total = 0
    found = []

    for w in generate_strings(MAX_LENGTH):
        total += 1
        if naive_inventory_checker(w) != inventory_dfa.run(w)[0]:
            found.append(w)

    return total, found


def rejected_tab():

    st.markdown(
        '<div class="rule"><b>Incorrect assumption:</b> a command log satisfies Investigation 1 '
        'whenever the numbers of p and d are equal.<br>'
        '<b>Why it fails:</b> it only checks the final count and ignores the prefix conditions '
        '(never below 0, never above 3).</div>',
        unsafe_allow_html=True,
    )

    if st.button("Test the assumption on all strings", type="primary"):
        st.session_state["counterexamples_visible"] = True
    if not st.session_state.get("counterexamples_visible", False):
        return

    with st.spinner("Comparing with the correct DFA..."):
        total, found = find_counterexamples()

    c1, c2, c3 = st.columns(3)
    with c1:
        card("Inputs tested", f"{total:,}")
    with c2:
        card("Wrong answers", f'<span style="color:{REJECT}">{len(found):,}</span>')
    with c3:
        card("Shortest counterexample", f"<code>{found[0]}</code>")

    # one counterexample of each kind of violation
    for label, w in [
        ("Negative inventory (invalid drop)", found[0]),
        ("Exceeds capacity (more than 3 items)", "ppppdddd"),
    ]:
        result, trace = inventory_dfa.run(w)

        st.markdown(
            f'<div class="card"><div class="label">{label}</div>'
            f'<p style="margin:0.4rem 0">Input <code>{w}</code>: the assumption says '
            f'{badge(True)}, the correct DFA says {badge(result)}</p>'
            f'{trace_chips(w, trace, len(w))}</div>',
            unsafe_allow_html=True,
        )


# page layout
st.markdown(
    '<div class="hero"><div class="eyebrow">COSC 421 / THEORY OF COMPUTATION</div><h1>DockBot</h1><div class="hero-sub">Computational Feasibility Audit</div>'
    '<p>DFA simulation and formal verification · Fall 2026 · '
    'Yasmine El Hariri &amp; Rama Mohamad</p></div>',
    unsafe_allow_html=True,
)

tabs = st.tabs([
    "01  Inventory validation",
    "02  Command history",
    "03  Verification",
    "04  Individual examples",
    "05  Counterexamples",
])

with tabs[0]:
    simulator_tab("inv1")

with tabs[1]:
    simulator_tab("inv2")

with tabs[2]:
    verification_tab()

with tabs[3]:
    examples_tab()

with tabs[4]:
    rejected_tab()
