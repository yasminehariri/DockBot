# optional visual interface for the DockBot verification program
# run with: streamlit run app.py
# all automata and checkers are imported from the command-line program (no duplicated logic)

import pandas as pd
import html
import time
from pathlib import Path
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


st.set_page_config(page_title="DockBot | Control room", layout="wide")
st.markdown("<style>" + Path(__file__).with_name("dockbot.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)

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



CRATE_H = 17      # height of one crate in the drawing
TRAY_Y = 150      # crates are stacked upward from the robot's tray
MAX_SHOWN = 5     # taller stacks show a "+n" label instead


def crate_svg(x, y, label="", cls="", style=""):
    # one crate (optionally with a label such as "(" or "[")
    if label:
        # labelled crate (PDA stack symbol): plain face so the symbol is easy to read
        face = f'<text x="{x + 21}" y="{y + 13}" text-anchor="middle" font-size="14" font-weight="800" fill="#3b2508" font-family="Consolas, monospace">{html.escape(label)}</text>'
    else:
        face = f'<path d="M{x + 3} {y + 3} L{x + 39} {y + CRATE_H - 4} M{x + 39} {y + 3} L{x + 3} {y + CRATE_H - 4}" stroke="#b0803a" stroke-width="1.1"/>'
    return (f'<g class="crate {cls}" style="{style}">'
            f'<rect x="{x}" y="{y}" width="42" height="{CRATE_H - 1}" rx="2.5" fill="#e3b86e" stroke="#8a5f22" stroke-width="1.6"/>{face}</g>')


def robot(state_label, failed=False, move=None, crates=None, leaving=None, mood=None, dur=0.8):
    # move: "p" a crate is added, "d" the top crate is set down, "c" look around,
    #       "overflow" the stack topples, "fail" invalid move (shake)
    # crates: labels of the crates held after this step (bottom first); None hides the tray
    # leaving: label of the crate being set down (for "d")
    # mood: "happy" or "sad" on the last step
    color = "#ef6571" if failed else "#35d6c4"
    classes = " ".join(c for c in [f"act-{move}" if move else "", f"mood-{mood}" if mood else ""] if c)
    mouth = "M108 86 Q120 79 132 86" if mood == "sad" or failed else "M107 81 Q120 92 133 81" if mood == "happy" else "M109 82 Q120 88 131 82"

    # held crates, stacked on the tray
    pile = ""
    if crates is not None:
        shown = crates[-MAX_SHOWN:]
        for n, label in enumerate(shown):
            y = TRAY_Y - CRATE_H * (n + 1)
            is_new = move == "p" and n == len(shown) - 1
            side = -1 if n % 2 == 0 else 1
            style = f"--dy:{TRAY_Y + 8 - y}px;--sx:{side * (62 + 18 * n)}px;--rot:{side * 180}deg"
            pile += crate_svg(99, y, label, "new" if is_new else "held", style)
        if len(crates) > MAX_SHOWN:
            pile += f'<text x="146" y="{TRAY_Y - CRATE_H * MAX_SHOWN + 8}" font-size="11" fill="#bdd0e0">+{len(crates) - MAX_SHOWN}</text>'

    # crate being set down on the floor
    if move == "d" and leaving is not None:
        y = TRAY_Y - CRATE_H * (min(len(crates or []), MAX_SHOWN - 1) + 1)
        pile += crate_svg(99, y, leaving, "leaving", f"--dy:{TRAY_Y + 8 - y}px")

    # extra crate that does not fit (capacity exceeded)
    if move == "overflow":
        y = TRAY_Y - CRATE_H * (len(crates or []) + 1)
        pile += crate_svg(99, y, "", "new", f"--dy:{TRAY_Y + 8 - y}px;--sx:96px;--rot:180deg")

    tray = '<rect x="94" y="150" width="52" height="5" rx="2" fill="#5f7d94"/>' if crates is not None else ""

    return f'''<svg class="robot {classes}" style="--dur:{dur:.2f}s" viewBox="0 0 240 190" role="img" aria-label="DockBot robot">
    <ellipse cx="120" cy="175" rx="85" ry="9" fill="#132b40"/>
    <path class="beam" d="M120 72 L236 36 L236 108 Z" fill="{color}" opacity="0"/>
    <g class="botbody"><g class="idle">
      <path d="M120 38 V17" stroke="#8ea8bd" stroke-width="5"/><circle class="antenna" cx="120" cy="15" r="6" fill="{color}"/>
      <g class="head">
        <rect x="58" y="37" width="124" height="72" rx="23" fill="#dce7ef" stroke="#8ea8bd" stroke-width="3"/>
        <rect x="69" y="49" width="102" height="47" rx="14" fill="#102b40"/>
        <g class="eyes"><rect x="85" y="62" width="14" height="14" rx="5" fill="{color}"/><rect x="141" y="62" width="14" height="14" rx="5" fill="{color}"/></g>
        <path d="{mouth}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/>
      </g>
      <rect x="83" y="109" width="74" height="44" rx="12" fill="#91aabd"/>
      <path class="arm arm-l" d="M84 122 L66 136 L92 146" fill="none" stroke="#91aabd" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
      <path class="arm arm-r" d="M156 122 L174 136 L148 146" fill="none" stroke="#91aabd" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
      <rect x="88" y="153" width="26" height="16" rx="6" fill="#425e77"/><rect x="126" y="153" width="26" height="16" rx="6" fill="#425e77"/>
      {tray}
      <g class="pile">{pile}</g>
    </g></g></svg>'''


def command_tape(word, consumed, error_at=None):
    cells = []
    for i, char in enumerate(word):
        cls = "bad" if i == error_at else "active" if i == consumed else "done" if i < consumed else "pending"
        cells.append(f'<span class="token {cls}">{html.escape(char)}</span>')
    return '<div class="tape">' + (''.join(cells) or '<span class="token pending">ε</span>') + '</div>'


def controls(key, examples, default, allowed, alphabet_label):
    input_key = key + "-word"
    step_key = key + "-cursor"
    if input_key not in st.session_state:
        st.session_state[input_key] = default
    if step_key not in st.session_state:
        st.session_state[step_key] = 0
    def reset():
        st.session_state[step_key] = 0
    def example(w):
        st.session_state[input_key] = w
        reset()
    cols = st.columns(len(examples))
    for i, w in enumerate(examples):
        cols[i].button(show_word(w), key=f"{key}-example-{i}", on_click=example, args=(w,), width="stretch")
    word = st.text_input("Command sequence", key=input_key, on_change=reset, max_chars=80)
    if any(c not in allowed for c in word):
        st.error(f"Allowed symbols: {alphabet_label}.")
        return None
    return word


def player(key, last, draw):
    cursor = key + "-cursor"
    st.session_state[cursor] = min(st.session_state.get(cursor, 0), last)
    def move(delta):
        st.session_state[cursor] = max(0, min(last, st.session_state[cursor] + delta))
    def reset():
        st.session_state[cursor] = 0
    a,b,c,d,e = st.columns([1,1,1,1.4,2])
    a.button("Reset", key=key+"-reset", on_click=reset, width="stretch")
    b.button("Previous", key=key+"-prev", on_click=move, args=(-1,), disabled=st.session_state[cursor]==0, width="stretch")
    c.button("Next step", key=key+"-next", on_click=move, args=(1,), disabled=st.session_state[cursor]==last, width="stretch")
    play = d.button("Auto play", key=key+"-play", type="primary", disabled=last==0, width="stretch")
    speed = e.selectbox("Playback delay", [0.3,0.65,1.0], index=1, key=key+"-speed", format_func=lambda x: f"{x:g} s / step", label_visibility="collapsed")
    frame = st.empty()
    if play:
        start = st.session_state[cursor] if st.session_state[cursor] < last else 0
        for i in range(start, last+1):
            st.session_state[cursor] = i
            with frame.container():
                draw(i)
            if i < last:
                time.sleep(speed)
    else:
        with frame.container():
            draw(st.session_state[cursor])
    if play:
        st.rerun()


def status_html(finished, accepted):
    return badge(accepted) if finished else '<span class="badge running">IN PROGRESS</span>'



def stage(word, consumed, state, action, visual, finished,
          accepted, failed=False, error_at=None, bot=None):

    stage_html = (
        f'<div class="stage">'
        f'<div class="stage-top">'
        f'<span>LIVE EXECUTION / STEP {consumed:02d} OF {len(word):02d}</span>'
        f'{status_html(finished, accepted)}'
        f'</div>'
        f'{command_tape(word, consumed, error_at)}'
        f'<div class="stage-grid">'
        f'<div class="bot-panel">'
        f'{robot(state, failed, **(bot or {}))}'
        f'<div class="bot-label">DOCKBOT / {html.escape(state)}</div>'
        f'</div>'
        f'<div class="work-panel">{visual}</div>'
        f'</div>'
        f'<div class="action-line">'
        f'<span>BOT ACTION</span>'
        f'<strong>{html.escape(action)}</strong>'
        f'</div>'
        f'</div>'
    )

    stage_html = "".join(
        line.strip() for line in stage_html.splitlines()
    )

    st.markdown(stage_html, unsafe_allow_html=True)

    st.progress(
        consumed / len(word) if word else 1.0 if finished else 0.0
    )



def animation_time(key):
    # animations follow the chosen playback speed so they are never cut off
    speed = st.session_state.get(key + "-speed", 0.65)
    return max(0.3, min(0.9, speed * 0.9))


def robot_settings(key, word, trace, i, accepted):
    # how the robot looks at step i of a DFA page
    state = trace[i]
    finished = i == len(word)
    mood = ("happy" if accepted else "sad") if finished else None
    dur = animation_time(key)

    if key != "inv1":
        # history DFA: no cargo, the robot reads each command
        move = None if not i else ("c" if word[i-1] == "c" else "note")
        return dict(move=move, crates=None, mood=mood, dur=dur)

    def count(s):
        return None if s == "qD" else int(s[1:])

    now = count(state)
    if not i:
        return dict(crates=[""] * now, mood=mood, dur=dur)

    before = count(trace[i-1])
    char = word[i-1]

    if before is None:
        # already in the dead state: nothing changes
        return dict(crates=[], mood=mood, dur=dur)
    if now is None and char == "p":
        # capacity exceeded: the extra crate makes the stack topple
        return dict(move="overflow", crates=[""] * before, mood=mood, dur=dur)
    if now is None:
        # drop with an empty tray
        return dict(move="fail", crates=[], mood=mood, dur=dur)
    if char == "p":
        return dict(move="p", crates=[""] * now, mood=mood, dur=dur)
    if char == "d":
        return dict(move="d", crates=[""] * now, leaving="", mood=mood, dur=dur)
    return dict(move="c", crates=[""] * now, mood=mood, dur=dur)


def simulator_tab(key):
    info = INVESTIGATIONS[key]
    dfa = info["dfa"]
    st.subheader(info["title"])
    st.markdown(f'<div class="rule">{info["rule"]}</div>', unsafe_allow_html=True)
    st.caption("p = pick up  ·  d = drop  ·  c = scan")
    word = controls(key, info["examples"], "ppcdd" if key=="inv1" else "pcdd", ALPHABET, "p, d, c")
    if word is None:
        return
    accepted, trace = dfa.run(word)
    def draw(i):
        state = trace[i]
        char = word[i-1] if i else None
        failed = state == "qD"
        if key == "inv1":
            count = int(state[1]) if not failed else None
            slots = ''.join(f'<div class="cargo {"loaded" if count is not None and n < count else ""}">{"ITEM" if count is not None and n < count else "EMPTY"}</div>' for n in range(3))
            visual = f'<div class="panel-label">CARGO BAY / CAPACITY 3</div><div class="cargo-row">{slots if not failed else "<div class=hazard>Invalid inventory state</div>"}</div><div class="panel-note">{info["meaning"][state]}</div>'
            action = "Ready to receive commands" if not i else ("Remain in dead state" if trace[i-1]=="qD" else "Invalid drop or capacity exceeded" if failed else {"p":"Pick up one item", "d":"Drop one item", "c":"Scan; inventory unchanged"}[char])
        else:
            history = list(word[:i][-3:]); history = ["·"]*(3-len(history))+history
            visual = '<div class="panel-label">ROLLING COMMAND HISTORY</div><div class="history-row">' + ''.join(f'<div class="history-cell {"target" if j==0 else ""}"><small>{["3RD LAST","2ND LAST","LAST"][j]}</small><b>{x}</b></div>' for j,x in enumerate(history)) + '</div><div class="panel-note">Third position must contain c when input ends.</div>'
            action = "Initialize empty history" if not i else f"Read {char}; shift the history and append the new command"
        left,right=st.columns([1.1,1],gap="medium")
        with left:
            stage(word,i,state,action,visual,i==len(word),accepted,failed,bot=robot_settings(key,word,trace,i,accepted))
        with right:
            st.markdown("**Live state diagram**")
            st.graphviz_chart(dfa_diagram(dfa,info["order"],info["layout"],trace,i,info.get("positions")),width="stretch")
            st.caption("Yellow: current state. Blue: traversed transitions. Double circle: accepting state.")
            st.markdown(trace_chips(word,trace[:i+1],i),unsafe_allow_html=True)
        if i==len(word):
            if accepted: st.success(f"Accepted: finished in {state}.")
            else: st.error(f"Rejected: finished in {state}, which is not accepting.")
            st.caption(f"Independent checker: {'ACCEPT' if info['checker'](word) else 'REJECT'} · {'MATCH' if accepted==info['checker'](word) else 'MISMATCH'}")
    player(key,len(word),draw)
    with st.expander("Execution trace and transition table"):
        i=st.session_state[key+"-cursor"]
        st.dataframe(pd.DataFrame([[0,"—","—",trace[0],info["meaning"][trace[0]]]]+[[j,word[j-1],trace[j-1],trace[j],info["meaning"][trace[j]]] for j in range(1,i+1)],columns=["Step","Read","From","To","Meaning"]),hide_index=True,width="stretch")
        st.dataframe(pd.DataFrame([[s]+[dfa.delta[s][a] for a in "pdc"] for s in info["order"]],columns=["State","p","d","c"]),hide_index=True,width="stretch")


def pda_trace(word):
    # bottom marker is pushed by the initial epsilon transition.
    stack=["$"]
    frames=[dict(state="q0",stack=[],action="Ready; stack is empty",read="—",consumed=0,error=None), dict(state="q1",stack=stack.copy(),action="Initialize stack with $ (ε transition)",read="ε",consumed=0,error=None)]
    for i,char in enumerate(word):
        if char in "([":
            stack.append(char); action=f"PUSH {char} onto the stack"
        elif stack[-1]=={")":"(", "]":"["}.get(char):
            action=f"POP {stack.pop()} — matches {char}"
        else:
            frames.append(dict(state="q1",stack=stack.copy(),action=f"No valid transition for {char} with top {stack[-1]}",read=char,consumed=i,error=i))
            return False,frames
        frames.append(dict(state="q1",stack=stack.copy(),action=action,read=char,consumed=i+1,error=None))
    if stack==["$"]:
        frames.append(dict(state="q2",stack=[],action="POP $ by ε transition; accept",read="ε",consumed=len(word),error=None))
        return True,frames
    frames.append(dict(state="q1",stack=stack.copy(),action="Input ended with unmatched opening brackets; reject",read="ε",consumed=len(word),error=None))
    return False,frames


def pda_tab():
    st.subheader("Balanced delimiter validation")
    st.markdown('<div class="rule">A closing bracket must match the most recent unmatched opening bracket. Accept only when all brackets are matched.</div>',unsafe_allow_html=True)
    word=controls("pda",["", "()", "([()])", "([)]", "(()", "]"],"([()])",set("()[]"),"( ) [ ]")
    if word is None: return
    accepted,frames=pda_trace(word)
    def draw(i):
        f=frames[i]; stack=f["stack"]; finished=i==len(frames)-1
        cells=''.join(f'<div class="stack-item {"top" if j==0 else ""} {"bottom" if x=="$" else ""}">{html.escape(x)} <small>{"TOP" if j==0 else ""}</small></div>' for j,x in enumerate(reversed(stack)))
        visual=f'<div class="panel-label">LIFO STACK / DEPTH {max(0,len(stack)-1)}</div><div class="stack-well">{cells or "<span class=panel-note>EMPTY STACK</span>"}</div><div class="panel-note">Top is the next symbol to be popped.</div>'
        left,right=st.columns([1.2,1],gap="medium")
        held = [x for x in stack if x != "$"]
        before = [x for x in frames[i-1]["stack"] if x != "$"] if i else []
        move = "fail" if f["error"] is not None else "p" if f["action"].startswith("PUSH") else "d" if f["action"].startswith("POP") and f["read"] != "ε" else None
        bot = dict(move=move, crates=held, leaving=before[-1] if move == "d" and before else None,
                   mood=("happy" if accepted else "sad") if finished else None, dur=animation_time("pda"))
        with left: stage(word,f["consumed"],f["state"],f["action"],visual,finished,accepted,finished and not accepted,f["error"],bot=bot)
        with right:
            st.markdown("**PDA state diagram**")
            dot='''digraph {rankdir=LR; node[shape=circle,style=filled,fillcolor=white]; start[shape=point]; start->q0; q0->q1[label="ε, ε → $"]; q1->q1[label="(, ε → (\\n[, ε → [\\n), ( → ε\\n], [ → ε"]; q1->q2[label="ε, $ → ε"]; q2[shape=doublecircle]; ''' + f'{f["state"]}[fillcolor="#ffd43b"];}}'
            st.graphviz_chart(dot,width="stretch")
            st.caption("The final ε transition is taken only after all input has been consumed. A missing transition rejects the input.")
            st.metric("Current stack top",stack[-1] if stack else "Empty")
            st.metric("Last symbol read",f["read"])
        if finished:
            (st.success if accepted else st.error)("Accepted: all delimiters matched." if accepted else "Rejected: mismatched or unmatched delimiters.")
    player("pda",len(frames)-1,draw)
    with st.expander("PDA execution trace and transition rules"):
        i=st.session_state["pda-cursor"]
        st.dataframe(pd.DataFrame([dict(Step=j,Read=f["read"],State=f["state"],Stack=" ".join(f["stack"]) or "ε",Action=f["action"]) for j,f in enumerate(frames[:i+1])]),hide_index=True,width="stretch")
        st.dataframe(pd.DataFrame([["q0","ε","ε","q1","$"],["q1","(","ε","q1","("],["q1","[","ε","q1","["],["q1",")","(","q1","ε"],["q1","]","[","q1","ε"],["q1","ε","$","q2","ε"]],columns=["From","Read","Pop","To","Push"]),hide_index=True,width="stretch")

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



st.markdown('<div class="hero"><div class="eyebrow">COSC 421 / THEORY OF COMPUTATION</div><h1>DockBot <span>Control room</span></h1><p>Computational feasibility audit · Interactive automata laboratory</p></div>',unsafe_allow_html=True)
# Horizontal navigation renders only the active investigation, so playback cannot run in a hidden panel.
labels=["01 Inventory DFA","02 History DFA","03 Stack PDA","04 Verification","05 Team examples","06 Counterexamples"]
page=st.radio("Investigation",labels,horizontal=True,label_visibility="collapsed",key="navigation")
if page==labels[0]: simulator_tab("inv1")
elif page==labels[1]: simulator_tab("inv2")
elif page==labels[2]: pda_tab()
elif page==labels[3]: verification_tab()
elif page==labels[4]: examples_tab()
else: rejected_tab()