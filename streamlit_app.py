"""Metric Lab: JT FlexBuy Launch Review. Entry point for Streamlit.

Run locally:  streamlit run streamlit_app.py
"""
from __future__ import annotations

import random
import re
import time
from functools import partial
from pathlib import Path

import pandas as pd
import streamlit as st

from metric_lab import content as C
from metric_lab import scoring as S
from metric_lab.charts import figure, weeks_from_selection
from metric_lab.logger import log, to_csv

st.set_page_config(page_title="Metric Lab: JT FlexBuy Launch Review", layout="wide")

COMMON = C.common()
ROLES, ISSUES, DECISIONS = COMMON["roles"], COMMON["issue_types"], COMMON["decisions"]
ROLE_NOUNS = COMMON["role_nouns"]   # "This is a guardrail." reads better than the full option label
CONF_LEVELS = COMMON["confidence_levels"]
MIN_WORDS = 10                      # lowered twice after feedback that writing felt like a language test
PRIMER = C.primer()
COURSE = C.course()
PRE_PAGE, POST_PAGE = "Baseline check", "Progress check"
TRANSFER_PAGE, REFLECT_PAGE = "Apply it: a new feature", "Reflect"
GUIDE_PAGE = "Read the guide"
GUIDE_FILE = Path(__file__).parent / "docs" / "Written_Guide.md"


def arm() -> str:
    """Evaluation arm, set by the study link: ?arm=guide shows the written guide in place of the scenarios
    (the comparison condition); anything else is the full Metric Lab experience."""
    a = st.query_params.get("arm", "lab")
    a = "guide" if a == "guide" else "lab"
    if st.session_state.get("arm_logged") != a:
        st.session_state["arm_logged"] = a
        log("course", "start", "arm_assigned", arm=a)
    return a
PRIMER_PAGE = PRIMER["title"]
LESSONS = {l["id"]: l for l in PRIMER["lessons"]}
LESSON_FOR_ISSUE = {i: l["id"] for l in PRIMER["lessons"] for i in l["issue_types"]}
STAGES = ["brief", "metrics", "dashboard", "decision", "summary"]
STAGE_LABELS = ["Briefing", "Choose and define metrics", "Read the dashboard", "Decide and justify", "Summary"]


# ------------------------------------------------------------------ state helpers
def state(sid: str) -> dict:
    return st.session_state.setdefault(f"sc_{sid}", {
        "stage": "brief", "sort": None, "define": None, "flags": [], "flag_result": None, "hints": [],
        "sel_ver": 0, "decision": None, "self_rating": None, "next_flag_id": 0,
        "first_impression": None, "retrieval": None, "coverage": None,
        "stage_t0": time.time(), "times": {},
    })


def go(sid: str, stage: str) -> None:
    """Move to a stage and record time spent in the previous one (time on task, for the evaluation)."""
    stt = state(sid)
    spent = round(time.time() - stt.get("stage_t0", time.time()), 1)
    stt["times"][stt["stage"]] = stt["times"].get(stt["stage"], 0) + spent
    log(sid, stt["stage"], "stage_time", seconds=spent)
    stt["stage"], stt["stage_t0"] = stage, time.time()
    log(sid, stage, "stage_enter")


def reset_scenario(sid: str) -> None:
    for k in [k for k in st.session_state if k.startswith(f"{sid}_") or k == f"sc_{sid}"]:
        del st.session_state[k]
    log(sid, "brief", "scenario_restart")


def shuffled(items: list, seed: str) -> list:
    """Stable shuffle, so content authored in grouped order is not shown grouped."""
    out = list(items)
    random.Random(seed).shuffle(out)
    return out


_POSITIONS = [2, 0, 1, 1, 2, 0, 0, 1, 2, 2, 1, 0]   # where the answer lands, item by item: balanced, no pattern


def balanced_order(n_options: int, answer: int, k: int) -> list[int]:
    """Option indices in display order, with the correct answer placed at a balanced position for item k.
    Values stay the original indices, so scoring is unchanged."""
    target = _POSITIONS[k % len(_POSITIONS)] % n_options
    others = [i for i in range(n_options) if i != answer]
    return others[:target] + [answer] + others[target:]


def plain(text: str) -> str:
    """Undo markdown escaping for widgets that show plain text (select boxes)."""
    return text.replace("\\$", "$")


PRODUCTS = pd.DataFrame([
    ["JT FlexBuy", C.md("$50 to $499.99"), "4 monthly installments", "0% interest, no fee"],
    ["JT FlexBuy Plus", C.md("$500 and above"), "4 monthly installments", "0% interest, 4.5% fee"],
    ["JT FlexBuy Plan", C.md("$500 and above"), "6, 12, or 24 monthly installments",
     "Fixed interest rate (illustrative 15.99% APR)"],
], columns=["Product", "Purchase size", "Structure", "Cost to customer"]).set_index("Product")


def products_expander(where=st, expanded: bool = False) -> None:
    """Product terms available during the exercises, not only on the start page (learner feedback)."""
    exp = where.expander("The three JT FlexBuy products", expanded=expanded)
    exp.table(PRODUCTS)
    exp.caption("All terms are illustrative. Other card products, such as a credit card at about 24% APR, "
                "are part of the bank's wider business.")


def patterns_expander(where=st, label: str = "What do these patterns mean?") -> None:
    """Plain-language meaning of each pattern, from the primer, so novices can choose without guessing."""
    exp = where.expander(label)
    for issue, name in ISSUES.items():
        lid = LESSON_FOR_ISSUE.get(issue)
        meaning = LESSONS[lid]["one_line"] if lid else ""
        exp.markdown(f"**{name}.** {meaning}")


def glossary_expander(where=st) -> None:
    exp = where.expander("Glossary")   # pre-training: key terms available before and during the scenarios
    for term, meaning in COMMON["glossary"].items():
        exp.markdown(f"**{term}:** {C.md(meaning)}")


# ------------------------------------------------------------------ sidebar
def notes_on() -> bool:
    if "design_notes" not in st.session_state:
        st.session_state["design_notes"] = st.query_params.get("notes", "") in ("1", "on", "true")
    return st.session_state["design_notes"]


def design_note(key: str) -> None:
    """For reviewers: name the course principle behind the feature on screen (off by default)."""
    if notes_on() and key in COURSE["design_notes"]:
        st.info(f"**Design note.** {COURSE['design_notes'][key]}", icon=":material/school:")


def sidebar() -> str:
    st.sidebar.markdown("## Metric Lab")
    st.sidebar.caption("Launch review simulator. JT Morgan, JT FlexBuy, and all data are fictional.")
    form_order()                                       # assign and log the quick-check order at session start
    middle = [GUIDE_PAGE] if arm() == "guide" else [PRIMER_PAGE] + [s["title"] for s in C.scenarios()]
    pages = ["Start here", PRE_PAGE] + middle + [POST_PAGE, TRANSFER_PAGE, REFLECT_PAGE, "My results"]
    page = st.sidebar.radio("Go to", pages, key="page")
    st.sidebar.divider()
    st.sidebar.markdown("**Your progress**")
    a = assess()
    lines = [(PRE_PAGE, "pre" in a)]
    if arm() == "guide":
        lines.append(("Read the guide", st.session_state.get("guide_done", False)))
    for s in (C.scenarios() if arm() == "lab" else []):
        stg = state(s["id"])["stage"]
        lines.append((s["title"].split(":")[0], "Done" if stg == "summary" else
                      ("Not started" if stg == "brief" else STAGE_LABELS[STAGES.index(stg)])))
    lines += [(POST_PAGE, "post" in a), ("Apply it", "transfer" in a), ("Reflect", "reflect" in a)]
    for name, status in lines:
        status = ("Done" if status else "Not started") if isinstance(status, bool) else status
        st.sidebar.markdown(f"{'**Done**' if status == 'Done' else status} · {name}")
    st.sidebar.divider()
    glossary_expander(st.sidebar)
    products_expander(st.sidebar)
    notes_on()
    if st.sidebar.toggle("Show design notes (for reviewers)", key="design_notes",
                         help="Adds a short note naming the course principle behind each feature."):
        st.sidebar.caption(COURSE["design_notes"]["intro"])
    st.sidebar.caption("Progress is kept only while this browser tab is open. "
                       "Download your activity log before closing the tab.")
    st.sidebar.download_button("Download activity log (CSV)", to_csv(), "metric_lab_log.csv",
                               "text/csv", key="dl_sidebar")
    return page


# ------------------------------------------------------------------ start page
def guide_start_page() -> None:
    st.title("Measuring a Digital Feature")
    st.write("Welcome. This short course teaches how to judge whether a new digital feature is working, using a "
             "fictional bank's buy now, pay later launch as the example. It takes about 70 minutes, and you can "
             "do it in short sessions.")
    st.subheader("Your path")
    steps = [(PRE_PAGE, 5, "Shows what you already know."), (GUIDE_PAGE, 45, "The study material."),
             (POST_PAGE, 5, "The same ideas in new situations."), (TRANSFER_PAGE, 10, "Apply it to a new feature."),
             (REFLECT_PAGE, 3, "A few quick questions.")]
    for i, (page, minutes, why) in enumerate(steps, 1):
        c1, c2 = st.columns([4, 1])
        c1.markdown(f"**{i}. {page}** · about {minutes} min  \n{why}")
        c2.button("Open", key=f"gpath_{i}", on_click=_go(page), width="stretch")


def guide_page() -> None:
    """The comparison condition: the same content as Metric Lab, as static text and charts."""
    if "guide_t0" not in st.session_state:
        st.session_state["guide_t0"] = time.time()
        log("course", "guide", "guide_opened")
    design_note("guide")
    text = GUIDE_FILE.read_text() if GUIDE_FILE.exists() else "The guide is missing."
    for block in re.split(r"(!\[[^\]]*\]\([^)]+\))", text):
        m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", block)
        if m:
            st.image(str(GUIDE_FILE.parent / m.group(2)), caption=None, width="stretch")
        elif block.strip():
            st.markdown(C.md(block))
    if not st.session_state.get("guide_done"):
        st.button("I've finished reading", type="primary", key="guide_done_btn", on_click=_finish_guide)


def _finish_guide() -> None:
    st.session_state["guide_done"] = True
    log("course", "guide", "guide_finished", seconds=round(time.time() - st.session_state.get("guide_t0", time.time())))
    st.session_state["page"] = POST_PAGE


def start_page() -> None:
    st.title("Metric Lab: JT FlexBuy Launch Review")
    design_note("start")
    st.write("You are an analyst at **JT Morgan**, a fictional bank that has launched **JT FlexBuy**, a buy now, "
             "pay later feature in its mobile app. Leadership wants to know whether the launch is working. In three "
             "short scenarios, you will choose and define the right metrics, read a dashboard of launch data, and "
             "make a recommendation, the way a real launch review works.")
    st.write("Reading data well is a skill built through practice, not a talent you either have or do not. "
             "This is a low-stakes place to practice it.")
    total = sum(step["minutes"] for step in COURSE["path"])
    st.subheader(f"Your path (about {total} minutes, in short sessions if you like)")
    for i, step in enumerate(COURSE["path"], 1):
        c1, c2 = st.columns([4, 1])
        c1.markdown(f"**{i}. {step['step']}** · about {step['minutes']} min  \n{step['why']}")
        c2.button("Open", key=f"path_{i}", on_click=lambda p=step["page"]: st.session_state.update(page=p),
                  width="stretch")
    st.caption("Your progress is shown in the sidebar. Every step is optional, but the baseline and progress "
               "checks show you what changed.")
    st.info(f"**New to dashboards?** Take **{PRIMER_PAGE}** (step 2) before the scenarios: seven short, "
            "plain-language lessons on the ideas the scenarios use. If you read dashboards at work, you can go "
            "straight to Scenario 1 and come back to a lesson whenever the review points you to one.")
    st.button(f"Open {PRIMER_PAGE}", key="start_primer", on_click=lambda: st.session_state.update(page=PRIMER_PAGE))
    st.subheader("The three JT FlexBuy products")
    st.table(PRODUCTS)
    st.caption("All product terms are illustrative and do not describe any real institution's products.")

    st.subheader("The measurement flywheel: adoption, engagement, value")
    st.write("- **Adoption:** are eligible customers trying it?\n"
             "- **Engagement:** do they come back?\n"
             "- **Value:** does it create real value for the bank and the customer, net of losses?\n\n"
             "Each turn of the flywheel feeds the next: customers who adopt can engage, and engaged customers "
             "create value. A problem at any stage slows the whole wheel.")
    st.write("Within each stage, metrics play one of three roles:")
    st.write("- **Success metrics** tell you whether the feature is working.\n"
             "- **Guardrails** must not get worse while you chase success.\n"
             "- **Vanity metrics** look impressive but do not support a decision.")

    st.subheader("How each scenario works")
    st.write("1. **Choose and define metrics:** sort candidate metrics into success, guardrail, or vanity, then "
             "build one metric yourself.\n"
             "2. **Read the dashboard:** record observations: mark the weeks where something looks misleading "
             "and choose the pattern that explains it. Before submitting, say how sure you are that you spotted "
             "everything. Some charts have nothing wrong with them.\n"
             "3. **Decide and justify:** recommend ship, iterate, or roll back, then compare your reasoning with "
             "an expert's.")
    st.info("Support fades as you go. Scenario 1 is a worked example with hints, Scenario 2 offers hints on "
            "request, and Scenario 3 has no walkthrough but still offers a few hints if you get stuck. Plan on 10 "
            "to 20 minutes per scenario.")
    c1, c2 = st.columns(2)
    with c1:
        patterns_expander(st, "Patterns to look for")
    with c2:
        glossary_expander()


# ------------------------------------------------------------------ stage: brief
def stage_brief(sc: dict) -> None:
    design_note("brief")
    sid, stt = sc["id"], state(sc["id"])
    b = sc["briefing"]
    with st.container(border=True):
        st.markdown(f"**From:** {b['from']}  \n**Subject:** {b['subject']}")
        for para in b["body"]:
            st.write(para)
    if sc.get("plain_summary"):   # plain-language version of the memo (peer feedback: "ELI5 some sections")
        st.info(f"**In plain words:** {sc['plain_summary']}")
    st.markdown(f"**Why this matters:** {sc['why_it_matters']}")
    st.markdown("**In this scenario you will:**")
    st.write("\n".join(f"- {o}" for o in sc["objectives"]))
    st.caption(f"Support level: **{sc['support']['label']}**. {sc['support']['description']}")

    # Productive failure: commit to a first impression before any guidance; revisited in the summary.
    fi = sc["first_impression"]
    st.subheader("Your first impression")
    impression = st.radio(fi["question"], list(fi["options"]), format_func=fi["options"].get, index=None,
                          key=f"{sid}_fi", disabled=stt["first_impression"] is not None)

    # Retrieval practice from earlier scenarios (testing effect; Gagne's "stimulate recall").
    ready_retrieval = True
    if sc.get("retrieval"):
        st.subheader("Quick recall check")
        design_note("recall")
        st.caption("Two questions on what earlier scenarios covered. Recalling helps you remember.")
        answers = []
        for i, q in enumerate(sc["retrieval"]):
            answers.append(st.radio(q["q"], list(range(len(q["options"]))), index=None,
                                    format_func=lambda k, q=q: q["options"][k], key=f"{sid}_rq_{i}",
                                    disabled=stt["retrieval"] is not None))
        if stt["retrieval"] is None:
            ready_retrieval = False
            if st.button("Check my recall", key=f"{sid}_rq_check"):
                if any(a is None for a in answers):
                    st.warning("Answer both questions first.")
                else:
                    stt["retrieval"] = S.score_retrieval(answers, sc["retrieval"])
                    log(sid, "brief", "retrieval_checked", n_correct=stt["retrieval"]["n_correct"],
                        answers=answers)
                    st.rerun()
        else:
            for r in stt["retrieval"]["results"]:
                (st.success if r["correct"] else st.warning)(
                    ("Correct. " if r["correct"] else f"Not quite: the answer is \"{r['answer_text']}\". ") + r["why"])
            ready_retrieval = True

    if st.button("Start: choose the metrics", type="primary", key=f"{sid}_go_metrics"):
        if impression is None:
            st.warning("Choose a first impression before you start. There is no wrong answer here.")
        elif not ready_retrieval:
            st.warning("Check your recall answers before you start.")
        else:
            stt["first_impression"] = impression
            log(sid, "brief", "first_impression", choice=impression)
            go(sid, "metrics")
            st.rerun()


# ------------------------------------------------------------------ stage: metrics (+ define it)
def stage_metrics(sc: dict) -> None:
    design_note("metrics")
    sid, stt = sc["id"], state(sc["id"])
    st.write(f"Leadership wants to know whether **{sc['layer'].lower()}** is on track. "
             "Sort each candidate metric into the role it should play in this launch review.")
    checked = stt["sort"] is not None
    metrics = shuffled(_sort_metrics(sc), sid)
    answers = {}
    for i, m in enumerate(metrics):
        answers[m["name"]] = st.radio(
            m["name"], list(ROLES), format_func=ROLES.get, index=None, horizontal=True,
            key=f"{sid}_m_{i}", disabled=checked)
        if checked:
            r = next(r for r in stt["sort"]["results"] if r["name"] == m["name"])
            msg = (f"Correct: {ROLES[r['correct_role']]}. " if r["correct"]
                   else f"Not quite. This is a **{ROLE_NOUNS[r['correct_role']]}**. ") + r["feedback"]
            (st.success if r["correct"] else st.warning)(msg)
    if not checked:
        n_missing = sum(v is None for v in answers.values())
        if st.button("Check my answers", type="primary", key=f"{sid}_check"):
            if n_missing:
                st.warning(f"Sort all metrics before checking ({n_missing} left).")
            else:
                stt["sort"] = S.score_sorting(answers, _sort_metrics(sc))
                log(sid, "metrics", "sort_checked", score=stt["sort"]["score"], answers=answers)
                st.rerun()
        return
    st.metric("Metrics sorted correctly", f"{stt['sort']['n_correct']} of {stt['sort']['n_total']}")
    st.caption("Your first answers are the ones recorded, so the feedback above is for learning, not for retrying.")
    _define_it(sc)


def _sort_metrics(sc: dict) -> list[dict]:
    """Six metrics per scenario instead of twelve (peer feedback: Scenario 1 felt long)."""
    keep = sc.get("sort_metrics")
    return [m for m in sc["metrics"] if m["name"] in keep] if keep else sc["metrics"]


def _define_it(sc: dict) -> None:
    """Build a metric from parts: practice in constructing, not only recognizing, a metric."""
    sid, stt = sc["id"], state(sc["id"])
    d = sc["define_it"]
    st.subheader(f"Define it: {d['metric']}")
    design_note("define")
    st.write(f"Build this metric yourself. It should answer: *{d['intent']}*")
    done = stt["define"] is not None
    choices = {}
    cols = st.columns(len(d["parts"]))
    for col, (key, part) in zip(cols, d["parts"].items()):
        opts = shuffled(list(part["options"]), f"{sid}_{key}")
        choices[key] = col.selectbox(plain(part["label"]), opts, index=None, format_func=plain,
                                     placeholder="Choose", key=f"{sid}_def_{key}", disabled=done)
    guardrail = st.text_input(d["guardrail_prompt"], key=f"{sid}_def_guard", disabled=done)
    if not done:
        if st.button("Check my metric", type="primary", key=f"{sid}_def_check"):
            if any(v is None for v in choices.values()) or len(guardrail.strip()) < 3:
                st.warning("Choose all three parts and name a guardrail first.")
            else:
                stt["define"] = S.score_definition(choices, d) | {"guardrail": guardrail}
                log(sid, "metrics", "definition_checked", choices=choices, guardrail=guardrail,
                    n_correct=stt["define"]["n_correct"])
                st.rerun()
        return
    for p in stt["define"]["parts"]:
        (st.success if p["correct"] else st.warning)(
            f"**{plain(p['label'])}:** {p['chosen']}. " +
            ("" if p["correct"] else f"A better choice is \"{p['correct_option']}\". ") + p["feedback"])
    st.markdown("**Guardrails an expert might name** (compare with yours):")
    st.write("\n".join(f"- {g}" for g in d["model_guardrails"]))
    if st.button("Continue to the dashboard", type="primary", key=f"{sid}_go_dash"):
        go(sid, "dashboard")
        st.rerun()


# ------------------------------------------------------------------ stage: dashboard
def _on_chart_select(sid: str, chart_id: str, key: str) -> None:
    sel = st.session_state.get(key, {}).get("selection")
    weeks = weeks_from_selection(sel)
    if weeks:
        st.session_state[f"{sid}_f_chart"] = chart_id
        st.session_state[f"{sid}_f_w0"], st.session_state[f"{sid}_f_w1"] = weeks
        # Clear the drawn box: starting a new drag inside an old box moved it instead of drawing a new one
        # (found live: a second drag returned weeks 12-12). The selection is redrawn as shading instead.
        state(sid)["sel_ver"] += 1
        title = plain({c["id"]: c for c in C.scenario(sid)["charts"]}[chart_id]["title"])
        # Visible confirmation: in testing, the form filled in off-screen and the drag looked broken.
        st.session_state[f"{sid}_sel_msg"] = (f"Selected weeks {weeks[0]}–{weeks[1]} on \"{title}\". "
                                              "Now choose the pattern in the observation panel.")
        log(sid, "dashboard", "chart_selection", chart=chart_id, weeks=weeks)


def _add_flag(sid: str) -> None:
    stt = state(sid)
    issue = st.session_state.get(f"{sid}_f_issue")
    w0, w1 = st.session_state.get(f"{sid}_f_w0"), st.session_state.get(f"{sid}_f_w1")
    if w0 is None or w1 is None or not issue:
        st.session_state[f"{sid}_f_error"] = ("Mark the weeks (drag across them on a chart, or pick them) and choose "
                                              "a pattern before adding the observation.")
        return
    st.session_state.pop(f"{sid}_f_error", None)
    fl = S.Flag(st.session_state[f"{sid}_f_chart"], (w0, w1),
                issue, None, {"id": stt["next_flag_id"]})
    stt["next_flag_id"] += 1
    stt["flags"].append(fl)
    stt["sel_ver"] += 1                      # clears the box selection on every chart
    st.session_state[f"{sid}_f_issue"] = None
    st.session_state[f"{sid}_f_w0"] = st.session_state[f"{sid}_f_w1"] = None   # no default range to submit blindly
    log(sid, "dashboard", "flag_added", chart=fl.chart, weeks=fl.weeks, issue=fl.issue)


def _remove_flag(sid: str, flag_id: int) -> None:
    stt = state(sid)
    stt["flags"] = [f for f in stt["flags"] if f.meta.get("id") != flag_id]
    log(sid, "dashboard", "flag_removed", flag_id=flag_id)


def _chart_alt(ch: dict, seg: str) -> str:
    names = ", ".join(s["label"] for s in ch["series"])
    return f"Line chart: {plain(ch['title'])}, weeks 1 to 12, for {seg}. Series: {names}."


def stage_dashboard(sc: dict) -> None:
    design_note(f"dashboard_{sc['id']}")
    sid, stt = sc["id"], state(sc["id"])
    charts = {c["id"]: c for c in sc["charts"]}
    traps = C.traps(sid)
    result = stt["flag_result"]
    submitted = result is not None

    seg = st.radio("Show data for", sc["segments"], horizontal=True, key=f"{sid}_seg",
                   on_change=lambda: log(sid, "dashboard", "segment_changed",
                                         segment=st.session_state[f"{sid}_seg"]))
    if sc.get("segment_note"):
        st.caption(sc["segment_note"])
    a1, a2 = st.columns(2)
    with a1:
        with st.expander("How to read these charts"):
            st.write(PRIMER["how_to_read"])
    with a2:
        products_expander(st)

    if not submitted and sc["support"]["walkthrough_traps"]:
        with st.container(border=True):
            st.markdown("**Senior analyst walkthrough**")
            for tid in sc["support"]["walkthrough_traps"]:
                for i, step in enumerate(sc["walkthrough"][tid], 1):
                    st.write(f"{i}. {step}")

    shades: dict[str, list] = {cid: [] for cid in charts}
    if not submitted:
        for t in traps:
            if t["id"] in sc["support"]["highlight_traps"]:
                for cid in t["charts"]:
                    shades[cid].append((t["weeks"], "guide"))
    else:
        found = {s["trap_id"] for s in result["scored"] if s["outcome"] in ("correct", "partial")}
        for t in traps:
            shades[t["charts"][0]].append((t["weeks"], "found" if t["id"] in found else "missed"))

    if not submitted:
        w_a, w_b = st.session_state.get(f"{sid}_f_w0"), st.session_state.get(f"{sid}_f_w1")
        pending_chart = st.session_state.get(f"{sid}_f_chart")
        if w_a is not None and w_b is not None and pending_chart in shades:
            shades[pending_chart].append((sorted([w_a, w_b]), "pending"))   # show the marked weeks on the chart
        if msg := st.session_state.pop(f"{sid}_sel_msg", None):
            st.toast(msg)
        _sticky_panel_css(sid)
        left, right = st.columns([1.6, 1], gap="medium")
        with left:
            st.caption("To record an observation, drag a box across the weeks where something looks off (or "
                       "click a point). The observation panel fills in automatically. Some charts show nothing "
                       "unusual.")
            _charts(sc, charts, seg, shades, interactive=True, n_cols=1)
        with right:
            with st.container(border=True, key=f"{sid}_flagpanel"):
                _flag_builder(sc, charts)
                _hints(sc, traps)
                _submit_flags(sc, traps)
        return

    # After submitting, the review comes first in its own tab (segmenting: one task per view).
    review_tab, charts_tab = st.tabs(["Your review", "Charts with answers marked"])
    with review_tab:
        _flag_review(sc, charts, traps, result)
    with charts_tab:
        st.caption("Green shading: issues you found. Orange shading: issues you missed.")
        _charts(sc, charts, seg, shades, interactive=False, n_cols=2)


def _charts(sc: dict, charts: dict, seg: str, shades: dict, interactive: bool, n_cols: int) -> None:
    sid, stt = sc["id"], state(sc["id"])
    cols = st.columns(n_cols)
    for i, (cid, ch) in enumerate(charts.items()):
        frame = C.chart_frame(sid, ch, seg)
        fig = figure(frame, ch, shades[cid])
        with cols[i % n_cols]:
            st.markdown(f"**{ch['title']}**")
            if interactive:
                key = f"{sid}_chart_{cid}_{stt['sel_ver']}"
                st.plotly_chart(fig, key=key, on_select=partial(_on_chart_select, sid, cid, key),
                                selection_mode=("box", "points"), config={"displayModeBar": False},
                                alt=_chart_alt(ch, seg))
            else:
                st.plotly_chart(fig, key=f"{sid}_chart_{cid}_done", config={"displayModeBar": False},
                                alt=_chart_alt(ch, seg))
            with st.expander("View as a table"):   # text alternative to the chart (UDL)
                st.dataframe(frame.set_index("week").round(4), width="stretch")
    st.download_button("Download this scenario's data (CSV)", C.data(sid).to_csv(index=False).encode(),
                       f"{sid}_data.csv", "text/csv", key=f"{sid}_dl_data_{'live' if interactive else 'done'}",
                       help="Explore the raw weekly counts in your own tool, such as Excel, Tableau, or Power BI.",
                       on_click=lambda: log(sid, "dashboard", "data_downloaded"))


def _sticky_panel_css(sid: str) -> None:
    """Keep the flag panel beside the charts while scrolling (spatial contiguity). Container queries use the
    width of the main area, not the window, because the sidebar takes space: below 700 px the panel was too
    narrow to read (found live), so the columns stack and the panel scrolls normally."""
    st.markdown(f"""<style>
    [data-testid="stMainBlockContainer"] {{ container-type: inline-size; }}
    @container (min-width: 700px) {{
      div[data-testid="stColumn"]:has(.st-key-{sid}_flagpanel) {{
        position: sticky; top: 3.75rem; align-self: flex-start;
        max-height: calc(100vh - 5rem); overflow-y: auto; }}
    }}
    @container (max-width: 699px) {{
      div[data-testid="stHorizontalBlock"]:has(.st-key-{sid}_flagpanel) {{ flex-wrap: wrap; }}
      div[data-testid="stHorizontalBlock"]:has(.st-key-{sid}_flagpanel) > div[data-testid="stColumn"] {{
        min-width: 100% !important; flex: 1 1 100% !important; }}
    }}
    </style>""", unsafe_allow_html=True)


def _flag_builder(sc: dict, charts: dict) -> None:
    sid, stt = sc["id"], state(sc["id"])
    st.markdown("**Record an observation**")
    st.session_state.setdefault(f"{sid}_f_chart", next(iter(charts)))
    st.session_state.setdefault(f"{sid}_f_w0", None)   # no default: an untouched 1-12 range was credited
    st.session_state.setdefault(f"{sid}_f_w1", None)   # as a correct flag in live testing
    w_a, w_b = st.session_state[f"{sid}_f_w0"], st.session_state[f"{sid}_f_w1"]
    if w_a is None or w_b is None:
        st.caption("No weeks selected yet. Drag across a chart, or pick the weeks below.")
    st.selectbox("Chart", list(charts), format_func=lambda c: plain(charts[c]["title"]), key=f"{sid}_f_chart")
    w0, w1 = st.columns(2)
    w0.selectbox("From week", list(range(1, 13)), index=None, placeholder="Week", key=f"{sid}_f_w0")
    w1.selectbox("To week", list(range(1, 13)), index=None, placeholder="Week", key=f"{sid}_f_w1")
    st.selectbox("Which pattern explains it?", list(ISSUES), format_func=ISSUES.get, index=None,
                 placeholder="Choose a pattern", key=f"{sid}_f_issue")
    patterns_expander(st)
    st.button("Add observation", on_click=_add_flag, args=(sid,), key=f"{sid}_add", width="stretch")
    if err := st.session_state.get(f"{sid}_f_error"):
        st.warning(err)

    st.markdown(f"**Your observations ({len(stt['flags'])})**")
    if not stt["flags"]:
        st.caption("None yet.")
    for fl in stt["flags"]:
        st.write(f"{charts[fl.chart]['title']} · weeks {fl.weeks[0]}–{fl.weeks[1]} · {ISSUES[fl.issue]}")
        st.button("Remove", key=f"{sid}_rm_{fl.meta['id']}", on_click=_remove_flag, args=(sid, fl.meta["id"]))


def _hints(sc: dict, traps: list[dict]) -> None:
    """A "Need a hint?" button, available at any time (peer feedback on Milestone 1: do not lock help away;
    frame the first look as productive failure instead). Hints target issues not yet found, and the time
    and number of flags before each hint are logged, so help-seeking can still be studied."""
    sid, stt = sc["id"], state(sc["id"])
    if not sc["support"]["hints"]:
        return
    pool = [t["id"] for t in traps
            if t["id"] in sc["hints"] and t["id"] not in sc["support"]["walkthrough_traps"]]
    found = {s["trap_id"] for s in S.score_flags(stt["flags"], traps)["scored"] if s["outcome"] == "correct"}
    remaining = sorted((t for t in pool if t not in stt["hints"]), key=lambda t: t in found)
    for tid in stt["hints"]:
        st.info(f"Hint: {sc['hints'][tid]}")
    if not remaining:
        return
    waited = time.time() - stt.get("stage_t0", time.time())
    if not stt["hints"]:
        st.caption("Tip: take a first look on your own before asking. Struggling a little first makes the answer "
                   "stick better when you see it. When you are ready, a hint is one click away.")
    if st.button(f"Need a hint? ({len(remaining)} left)", key=f"{sid}_hint"):
        stt["hints"].append(remaining[0])
        log(sid, "dashboard", "hint_used", trap=remaining[0], seconds_on_dashboard=round(waited, 1),
            flags_before_hint=len(stt["flags"]))
        st.rerun()


def _submit_flags(sc: dict, traps: list[dict]) -> None:
    sid, stt = sc["id"], state(sc["id"])
    st.divider()
    confirm_empty = True
    with st.expander("Checks to run before you submit"):   # job aid for novices, not only after the fact
        st.write("\n".join(f"- {item}" for item in COMMON["process_checklist"]))
    if not stt["flags"]:
        confirm_empty = st.checkbox("I have reviewed the dashboard and found nothing worth noting.",
                                    key=f"{sid}_none_ok")
    coverage = st.radio("One question before you submit: how sure are you that you have found every issue on this "
                        "dashboard?", CONF_LEVELS, index=None, horizontal=True, format_func=lambda v: f"{v}%",
                        key=f"{sid}_cov")
    if st.button("Submit my observations for review", type="primary", key=f"{sid}_submit", disabled=not confirm_empty):
        if coverage is None:
            st.warning("Rate how confident you are that you found every issue before submitting.")
            return
        res = S.score_flags(stt["flags"], traps)
        res["guided"] = S.split_guided(res, sc["support"]["walkthrough_traps"], traps)
        stt["flag_result"], stt["coverage"] = res, coverage
        for s in res["scored"]:
            fl = s["flag"]
            log(sid, "dashboard", "flag_scored", chart=fl.chart, weeks=fl.weeks, issue=fl.issue,
                outcome=s["outcome"], trap=s["trap_id"],
                guided=s["trap_id"] in sc["support"]["walkthrough_traps"])
        log(sid, "dashboard", "flags_submitted", detected=res["detected"], partial=res["partial"],
            false_alarms=res["false_alarms"], missed=[t["id"] for t in res["missed"]],
            coverage_confidence=coverage, guided=res["guided"],
            hints_used=stt["hints"])
        st.rerun()


def _lesson_link(issue: str, key: str) -> None:
    """Point a missed issue at the primer lesson that teaches it (closing the gap the review revealed)."""
    lid = LESSON_FOR_ISSUE.get(issue)
    if lid:
        st.button(f"Review the idea: {LESSONS[lid]['title']}", key=key,
                  on_click=lambda: st.session_state.update(page=PRIMER_PAGE, primer_focus=lid))


OUTCOME_TEXT = {"correct": "Spotted and named", "partial": "Spotted",
                "false_alarm": "Not supported by the data", "duplicate": "Same as another observation"}


def _flag_review(sc: dict, charts: dict, traps: list[dict], res: dict) -> None:
    sid, stt = sc["id"], state(sc["id"])
    by_id = {t["id"]: t for t in traps}
    st.subheader("Review")
    design_note("review")
    a, b, c = st.columns(3)
    spotted = res.get("spotted", res["detected"] + res["partial"])
    a.metric("Issues spotted", f"{spotted} of {res['n_traps']}",
             help="You marked the right chart and weeks.")
    b.metric("Named precisely", f"{res['detected']} of {res['n_traps']}",
             help="You also chose the pattern that best explains it.")
    c.metric("Not supported by the data", res["false_alarms"])
    g = res.get("guided")
    if g and g["guided_total"]:
        st.caption(f"Spotted on your own: {g['independent_found']} of {g['independent_total']}. "
                   f"Spotted with the walkthrough: {g['guided_found']} of {g['guided_total']}.")
    for s in res["scored"]:
        fl, out = s["flag"], s["outcome"]
        head = (f"**{OUTCOME_TEXT[out]}:** {charts[fl.chart]['title']}, weeks {fl.weeks[0]}–{fl.weeks[1]}, "
                f"{ISSUES[fl.issue]}.")
        if out == "correct":
            t = by_id[s["trap_id"]]
            note = f" {t['accept_note']}" if fl.issue != t["issue"] and t.get("accept_note") else ""
            st.success(f"{head}{note} {t['explanation']}")
        elif out == "partial":   # located correctly: credit it, and treat the name as room for improvement
            t = by_id[s["trap_id"]]
            st.info(f"{head} You found the right place. Room to improve: a more precise name for this pattern is "
                    f"*{ISSUES[t['issue']]}*. {t['explanation']}")
            _lesson_link(t["issue"], f"{sid}_lesson_p_{t['id']}")
        elif out == "duplicate":
            t = by_id[s["trap_id"]]
            if fl.issue != t["issue"]:
                st.info(head + " This covers something you already spotted, with a different pattern. "
                        f"The best fit here is: *{ISSUES[t['issue']]}*.")
            else:
                st.info(head + " This was already credited to another observation.")
        else:
            st.warning(head + " Nothing misleading was planted here. Not every movement on a chart is a problem; "
                            "ask whether the change is larger than normal week-to-week noise.")
    for t in res["missed"]:
        st.warning(f"**Missed: {t['title']}** ({charts[t['charts'][0]]['title']}, weeks "
                 f"{t['weeks'][0]}–{t['weeks'][1]}). {ISSUES[t['issue']]}. {t['explanation']}")
        _lesson_link(t["issue"], f"{sid}_lesson_{t['id']}")
    st.markdown("**Confidence check**")
    if not res["scored"]:
        st.write("You did not record any observations, so the review above shows every planted issue.")
    if msg := S.coverage_message(stt.get("coverage"), spotted, res["n_traps"]):
        st.write(msg)
    with st.container(border=True):   # process-level feedback (Hattie & Timperley)
        st.markdown("**Checks to run on any dashboard**")
        st.write("\n".join(f"- {item}" for item in COMMON["process_checklist"]))
        st.caption(COMMON["mindset_note"])
    if st.button("Continue to the decision", type="primary", key=f"{sid}_go_dec"):
        go(sid, "decision")
        st.rerun()


# ------------------------------------------------------------------ stage: decision
def _findings_panel(sc: dict) -> None:
    """Carry the learner's own Stage 2 findings into the decision, so it is built on their evidence."""
    stt = state(sc["id"])
    res = stt["flag_result"]
    by_id = {t["id"]: t for t in C.traps(sc["id"])}
    found = [by_id[s["trap_id"]]["title"] for s in res["scored"] if s["outcome"] in ("correct", "partial")]
    missed = [t["title"] for t in res["missed"]]
    with st.container(border=True):
        st.markdown("**What the dashboard showed**")
        if found:
            st.write("You found:\n" + "\n".join(f"- {t}" for t in found))
        if missed:
            st.write("Revealed in the review:\n" + "\n".join(f"- {t}" for t in missed))


def stage_decision(sc: dict) -> None:
    design_note("decide")
    sid, stt = sc["id"], state(sc["id"])
    d = sc["decision"]
    done = stt["decision"] is not None
    _findings_panel(sc)
    products_expander(st)
    st.write(d["question"])
    st.caption("In plain words: **ship** means " + COMMON["decision_plain"]["ship"] + " **Iterate** means "
               + COMMON["decision_plain"]["iterate"] + " **Roll back** means " + COMMON["decision_plain"]["rollback"])
    choice = st.radio("Your recommendation", list(DECISIONS), format_func=DECISIONS.get, index=None,
                      key=f"{sid}_dec", disabled=done)
    st.markdown("**Which observations support your recommendation?** Select all that apply.")
    evidence = shuffled(d["evidence"], sid + "_ev")
    chosen = [e["id"] for e in evidence if st.checkbox(e["text"], key=f"{sid}_ev_{e['id']}", disabled=done)]
    if not done:
        st.markdown("**Your rationale.** Two or three plain sentences are enough; this is about reasoning, not "
                    "writing style.")
        st.button("Fill in sentence starters", key=f"{sid}_starters",
                  on_click=lambda: st.session_state.update({f"{sid}_rat": plain(C.md(COMMON["sentence_starters"]))}))
        text = st.text_area("Your rationale, as you would say it in the launch review", key=f"{sid}_rat",
                            height=130, placeholder=plain(C.md(COMMON["sentence_starters"])))
        n = S.word_count(text)
        st.caption(f"{n} words (at least {MIN_WORDS}). Word count updates when you click outside the box.")
        if st.button("Submit and compare with the expert", type="primary", key=f"{sid}_dec_submit"):
            problems = []
            if not choice:
                problems.append("choose a recommendation")
            if not chosen:
                problems.append("select at least one supporting observation")
            if n < MIN_WORDS:
                problems.append(f"write at least {MIN_WORDS} words")
            elif "[" in text:
                problems.append("replace the bracketed parts of the sentence starters with your own words")
            if problems:
                st.warning("Before submitting, please " + ", ".join(problems) + ".")
            else:
                stt["decision"] = S.score_decision(choice, chosen, d) | {"choice": choice, "text": text}
                log(sid, "decision", "decision_submitted", choice=choice, evidence=chosen, words=n, rationale=text,
                    **{k: v for k, v in stt["decision"].items() if k not in ("choice", "text", "decision_feedback")})
                st.rerun()
        return

    r = stt["decision"]
    st.subheader("How your decision compares")
    (st.success if r["decision_score"] == 1 else st.warning)(
        r["decision_feedback"])
    st.write(f"You cited **{r['required_cited']} of {r['required_total']}** key observations.")
    by_id = {e["id"]: e for e in d["evidence"]}
    for eid in d["required_evidence"]:
        if eid not in chosen:
            st.info(f"Key observation you did not cite: {by_id[eid]['text']}")
    for eid in r["irrelevant_cited"]:
        st.info(f"You cited: \"{by_id[eid]['text']}\" {by_id[eid]['why']}")
    yours, expert = st.columns(2)
    with yours:
        st.markdown("**Your rationale**")
        with st.container(border=True):
            st.write(r["text"])
    with expert:
        st.markdown("**Expert rationale**")
        with st.container(border=True):
            st.write(d["expert_rationale"])

    # One quick holistic rating right after the comparison (peer feedback: four criteria felt heavy).
    st.subheader("One quick rating")
    st.caption("Looking at your rationale next to the expert's, which level fits yours best? "
               + COMMON["rubric_note"])
    with st.expander("See an example rationale at each level"):   # exemplars convey quality (Sadler)
        for ex in sc["exemplars"]:
            st.write(f"- {ex}")
    rated = stt["self_rating"] is not None
    level = st.radio("My rationale is at level", [1, 2, 3, 4], index=None, key=f"{sid}_self", disabled=rated,
                     format_func=lambda lv: f"{lv}. {COMMON['self_levels'][lv - 1]}")
    if not rated and st.button("Save and see my summary", type="primary", key=f"{sid}_self_save"):
        if level is None:
            st.warning("Choose the level that best fits your rationale first.")
        else:
            stt["self_rating"] = level
            log(sid, "decision", "self_assessment", level=level)
            go(sid, "summary")
            st.rerun()


# ------------------------------------------------------------------ stage: summary
def stage_summary(sc: dict) -> None:
    design_note("summary")
    sid, stt = sc["id"], state(sc["id"])
    fr, dr = stt["flag_result"], stt["decision"]
    st.subheader("Your results for this scenario")
    a, b, c, d = st.columns(4)
    a.metric("Metrics sorted", f"{stt['sort']['n_correct']}/{stt['sort']['n_total']}")
    a.metric("Metric built", f"{stt['define']['n_correct']}/{stt['define']['n_total']} parts")
    g = fr.get("guided") or {}
    if g.get("guided_total"):
        b.metric("Spotted on your own", f"{g['independent_found']}/{g['independent_total']}",
                 help=f"Plus {g['guided_found']} of {g['guided_total']} found with the walkthrough.")
    else:
        b.metric("Issues spotted", f"{_spotted(fr)}/{fr['n_traps']}",
                 help="Observations named differently, and any not supported by the data, are listed on the dashboard review.")
    c.metric("Confidence vs. results", S.coverage_label(stt["coverage"], _spotted(fr), fr["n_traps"]),
             help=S.coverage_message(stt["coverage"], _spotted(fr), fr["n_traps"]) or None)
    d.metric("Decision", DECISIONS[dr["choice"]].split(":")[0], help=dr["decision_feedback"])
    minutes = sum(stt["times"].values()) / 60
    st.write(f"Hints used: {len(stt['hints'])}. Time on this scenario: about {minutes:.0f} min. "
             f"Your rating of your rationale: level {stt['self_rating']} of 4.")
    if msg := S.self_assessment_check({"overall": stt["self_rating"]}, dr["decision_score"], dr["evidence_score"]):
        st.info(msg)

    # Productive failure, consolidated: compare the first impression with the expert view.
    fi = sc["first_impression"]
    with st.container(border=True):
        st.markdown("**Before and after**")
        st.write(f"Before analyzing, you said: *{fi['options'].get(stt['first_impression'], 'no answer')}*.")
        st.write(f"After the analysis, the expert view is: {sc['expert_short']}")
        st.caption("What changed between your first impression and now is the part of this scenario most worth "
                   "remembering.")

    nxt = [s for s in C.scenarios() if s["order"] == sc["order"] + 1]
    if nxt:
        st.info(f"Next: **{nxt[0]['title']}**. Support will be lighter.")
        st.button(f"Go to {nxt[0]['title']}", type="primary", key=f"{sid}_next",
                  on_click=lambda t=nxt[0]["title"]: st.session_state.update(page=t))
    else:
        st.success(f"You have completed all three scenarios. Next: the **{POST_PAGE}**, the same ideas in new "
                   "situations, compared with your baseline.")
        st.button(f"Go to the {POST_PAGE}", type="primary", key=f"{sid}_next", on_click=_go(POST_PAGE))
    if st.button("Restart this scenario", key=f"{sid}_restart"):
        reset_scenario(sid)
        st.rerun()


# ------------------------------------------------------------------ scenario page
RENDER = {"brief": stage_brief, "metrics": stage_metrics, "dashboard": stage_dashboard,
          "decision": stage_decision, "summary": stage_summary}


def scenario_page(sc: dict) -> None:
    stt = state(sc["id"])
    st.title(sc["title"])
    idx = STAGES.index(stt["stage"])
    st.progress((idx + 1) / len(STAGES), text=f"Step {idx + 1} of {len(STAGES)}: {STAGE_LABELS[idx]}")
    RENDER[stt["stage"]](sc)


def results_page() -> None:
    st.title("My results")
    design_note("results")
    rows = []
    for sc in C.scenarios():
        stt = state(sc["id"])
        if stt["stage"] != "summary":
            rows.append([sc["title"], "In progress" if stt["stage"] != "brief" else "Not started", "", "", "", ""])
            continue
        fr = stt["flag_result"]
        rows.append([sc["title"], "Done", f"{stt['sort']['n_correct']}/{stt['sort']['n_total']}",
                     f"{stt['define']['n_correct']}/{stt['define']['n_total']}",
                     f"{_spotted(fr)}/{fr['n_traps']}",
                     f"{stt['coverage']}% sure · {S.coverage_label(stt['coverage'], _spotted(fr), fr['n_traps'])}"])
    st.table(pd.DataFrame(rows, columns=["Scenario", "Status", "Metrics sorted", "Metric built", "Issues spotted",
                                         "Sure you found everything?"]).set_index("Scenario"))
    _confidence_pattern()
    _course_results()
    st.subheader("Take it with you")
    _checklist_button("dl_checklist_results")
    st.download_button("Download activity log (CSV)", to_csv(), "metric_lab_log.csv", "text/csv", key="dl_results")


def _spotted(fr: dict) -> int:
    return fr.get("spotted", fr["detected"] + fr["partial"])


def _confidence_pattern() -> None:
    """Turn the one confidence rating per scenario into a pattern by concept, with the lesson to review."""
    rows = []
    for sc in C.scenarios():
        stt = state(sc["id"])
        if stt["stage"] != "summary":
            continue
        fr = stt["flag_result"]
        by_id = {t["id"]: t for t in C.traps(sc["id"])}
        guided = set(sc["support"]["walkthrough_traps"])   # walkthrough finds show guidance working, not skill
        found = {s["trap_id"] for s in fr["scored"] if s["outcome"] in ("correct", "partial")} - guided
        rows.append({"scenario": sc["title"].split(":")[0], "coverage": stt["coverage"],
                     "found_issues": [by_id[t]["issue"] for t in found],
                     "missed_issues": [t["issue"] for t in fr["missed"]]})
    if not rows:
        st.caption("Finish a scenario to see which ideas you have shown and which to review.")
        return
    pat = S.confidence_pattern(rows, LESSON_FOR_ISSUE)
    st.subheader("Where your confidence and your results differ")
    if pat["blind_spots"]:
        st.write("You were at least 80% sure you had found everything, but missed these. They are the most "
                 "useful ones to review, because confidence hides them:")
        for i, b in enumerate(pat["blind_spots"]):
            st.warning(f"**{ISSUES[b['issue']]}** ({', '.join(b['scenarios'])})")
            _lesson_link(b["issue"], f"res_blind_{i}")
    if pat["missed"]:
        st.write("Missed, and you were already unsure:")
        for i, m in enumerate(pat["missed"]):
            st.warning(f"**{ISSUES[m['issue']]}** ({', '.join(m['scenarios'])})")
            _lesson_link(m["issue"], f"res_missed_{i}")
    if not pat["blind_spots"] and not pat["missed"]:
        st.success("No gaps between your confidence and your results so far.")
    if pat["shown"]:
        st.write("Ideas you have shown you can spot: " +
                 ", ".join(f"*{ISSUES[s['issue']]}*" for s in pat["shown"]) + ".")


# ------------------------------------------------------------------ primer
def primer_page() -> None:
    """Plain-language introductory lessons, for learners outside the target audience (peer feedback)."""
    st.title(PRIMER_PAGE)
    design_note("primer")
    st.write(PRIMER["intro"])
    with st.container(border=True):
        st.markdown(f"**How to read the charts.** {PRIMER['how_to_read']}")
    done = st.session_state.setdefault("primer_checks", {})
    progress = st.empty()          # filled after the lessons, so a check answered this run is counted
    focus = st.session_state.get("primer_focus")
    for les in PRIMER["lessons"]:
        with st.expander(les["title"], expanded=(les["id"] == focus)):
            st.markdown(f"**In one sentence:** {les['one_line']}")
            st.markdown(f"**Everyday example:** {les['analogy']}")
            st.markdown(f"**At JT FlexBuy:** {les['bnpl']}")
            if ch := les.get("chart"):
                st.markdown(f"*{ch['title']}*")
                st.plotly_chart(_primer_figure(ch), key=f"primer_chart_{les['id']}",
                                config={"displayModeBar": False, "staticPlot": True},
                                alt=f"{ch['title']}. {ch['caption']}")
                st.caption(ch["caption"])
            st.markdown(f"**What to look for:** {les['look_for']}  \n*Where you will meet it:* {les['where']}")
            q = les["check"]
            ans = st.radio(f"Quick check: {q['q']}", list(range(len(q["options"]))), index=None,
                           format_func=lambda k, q=q: q["options"][k], key=f"primer_q_{les['id']}")
            if ans is not None:
                ok = ans == q["answer"]
                (st.success if ok else st.warning)(("Yes. " if ok else
                                                  f"Not quite: the answer is \"{q['options'][q['answer']]}\". ") + q["why"])
                if les["id"] not in done:
                    done[les["id"]] = ok
                    log("primer", "primer", "primer_check", lesson=les["id"], correct=ok)
    progress.progress(len(done) / len(LESSONS), text=f"Quick checks answered: {len(done)} of {len(LESSONS)}")
    first = C.scenarios()[0]["title"]
    st.button(f"Go to {first}", type="primary", key="primer_next",
              on_click=lambda: st.session_state.update(page=first))


def _primer_figure(ch: dict):
    import plotly.graph_objects as go_
    fig = go_.Figure()
    colors = ["#0072B2", "#E69F00", "#009E73"]   # Okabe-Ito, as in the scenario charts
    for i, s in enumerate(ch["series"]):
        if ch["kind"] == "bar":
            fig.add_bar(x=[str(x) for x in ch["x_labels"]], y=s["values"], name=s["label"],
                        marker_color=colors[i % 3])
        else:
            fig.add_scatter(x=ch["x_labels"], y=s["values"], name=s["label"], mode="lines+markers",
                            line=dict(color=colors[i % 3], width=3))
    fig.update_layout(height=260, margin=dict(l=10, r=10, t=30, b=10), showlegend=len(ch["series"]) > 1,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_yaxes(tickformat=ch["yfmt"], title_text=ch["y_title"], rangemode="tozero")
    if ch["kind"] != "bar":
        fig.update_xaxes(title_text="Week", dtick=1)
    return fig


# ------------------------------------------------------------------ course assessments (Milestone 3)
def assess() -> dict:
    return st.session_state.setdefault("assess", {})


def form_order() -> str:
    """Counterbalancing for the quick checks: "AB" gives Form A before and Form B after; "BA" the reverse.
    Assigned at random once per session (a study link can fix it with ?order=AB or ?order=BA) and logged,
    so a difficulty difference between the forms cannot pass for learning."""
    if "form_order" not in st.session_state:
        q = st.query_params.get("order", "")
        st.session_state["form_order"] = q if q in ("AB", "BA") else random.choice(["AB", "BA"])
        log("course", "start", "form_order_assigned", order=st.session_state["form_order"])
    return st.session_state["form_order"]


def form_for(slot: str) -> str:
    """Content form shown in a check slot ("pre" = before, "post" = after). In course.json, forms["pre"] is
    Form A and forms["post"] is Form B."""
    first = form_order() == "AB"
    return "pre" if (slot == "pre") == first else "post"


def _go(page: str):
    return lambda: st.session_state.update(page=page)


def check_page(form: str) -> None:
    """Pre- and post-check: parallel forms (same outcome and concept per item, new contexts)."""
    items, a = COURSE["forms"][form_for(form)], assess()
    pre = form == "pre"
    st.title(PRE_PAGE if pre else POST_PAGE)
    design_note("check_pre" if pre else "check_post")
    st.write(COURSE["check_intro_pre"] if pre else COURSE["check_intro_post"])
    if pre:
        with st.expander("About your data (please read)", expanded=form not in assess()):
            st.write(COURSE["consent"])
    not_sure = COURSE["not_sure"]
    if form in a:
        _check_result(form)
        return
    if not pre and "pre" not in a:
        st.caption(f"Tip: the {PRE_PAGE.lower()} is in the sidebar. Without it, you'll see this score but no comparison.")
    order = shuffled(items, f"check_{form}")    # stable shuffle; the parallel item is in a different position
    with st.form(f"check_{form}"):
        for n, it in enumerate(order, 1):
            opts = it["options"] + [not_sure]
            # Options in a fixed, balanced order per item ("not sure" stays last), so the answer's position
            # carries no cue; values are the original indices, so scoring is unchanged.
            k = int(it["id"].lstrip("q")) - 1
            order_idx = balanced_order(len(it["options"]), it["answer"], k + (5 if form_for(form) == "post" else 0)) \
                + [len(it["options"])]
            st.radio(f"**{n}.** {it['q']}", order_idx, index=None, key=f"{form}_{it['id']}",
                     format_func=lambda k, o=opts: o[k])
        st.radio("Last one: how many of these 12 do you think you got right?", list(range(13)), index=None,
                 horizontal=True, key=f"{form}_estimate")
        sent = st.form_submit_button("Submit", type="primary")
    if sent:
        answers = {it["id"]: st.session_state.get(f"{form}_{it['id']}") for it in items}
        if any(v is None for v in answers.values()):
            st.warning("Answer every question first. \"I'm not sure\" is a fine answer.")
            return
        res = S.score_check(answers, items, not_sure=None)
        for r, it in zip(res["results"], items):   # "not sure" is the last option of each item
            r["not_sure"] = r["chosen"] == len(it["options"])
            r["correct"] = r["correct"] and not r["not_sure"]
        res["n_not_sure"] = sum(r["not_sure"] for r in res["results"])
        res["estimate"] = st.session_state.get(f"{form}_estimate")
        res["misconceptions"] = S.misconceptions_held(res["results"], items)
        a[form] = res
        log("course", form, "check_submitted", form_version="A" if form_for(form) == "pre" else "B",
            n_correct=res["n_correct"], n_total=res["n_total"],
            estimate=res["estimate"], not_sure=res["n_not_sure"],
            misconceptions={k: len(v) for k, v in res["misconceptions"].items()},
            answers={r["id"]: r["chosen"] for r in res["results"]}, by_lo=res["by_lo"])
        st.rerun()


def _check_result(form: str) -> None:
    a, items = assess(), COURSE["forms"][form_for(form)]
    res = a[form]
    if form == "pre":
        _baseline_result(res, items)
        c1, c2 = st.columns(2)
        c1.button(f"Next: {PRIMER_PAGE}", type="primary", key="pre_next_primer", on_click=_go(PRIMER_PAGE),
                  width="stretch")
        c2.button("Skip to Scenario 1", key="pre_next_s1", on_click=_go(C.scenarios()[0]["title"]), width="stretch")
        return
    pre = a.get("pre")
    c1, c2, c3 = st.columns(3)
    c1.metric("Progress", f"{res['n_correct']} of {res['n_total']}")
    if pre:
        c2.metric("Baseline", f"{pre['n_correct']} of {pre['n_total']}")
        c3.metric("Change", f"{res['n_correct'] - pre['n_correct']:+d}")
    if msg := S.estimate_message(res.get("estimate"), res["n_correct"], res["n_total"]):
        st.write(msg)
    st.subheader("Question by question")
    if "transfer" not in a:
        # Answer explanations cover the ideas the transfer task scores, so they stay hidden until it is done.
        st.info("Explanations for each question unlock after you finish **Apply it: a new feature**, so they "
                "don't give away the next task. Come back here, or see them from **My results**.")
        st.button(f"Next: {TRANSFER_PAGE}", type="primary", key="post_next", on_click=_go(TRANSFER_PAGE))
        return
    by_id = {it["id"]: it for it in items}
    for r in res["results"]:
        it = by_id[r["id"]]
        head = f"**{it['q']}**  \nAnswer: {it['options'][it['answer']]}. {it['why']}"
        (st.success if r["correct"] else st.warning)(("Right. " if r["correct"] else "Worth another look. ") + head)
    st.button(f"Next: {TRANSFER_PAGE}", type="primary", key="post_next", on_click=_go(TRANSFER_PAGE))


def _explanations(results: list[dict], items: list[dict]) -> None:
    by_id = {it["id"]: it for it in items}
    for r in results:
        it = by_id[r["id"]]
        head = f"**{it['q']}**  \nAnswer: {it['options'][it['answer']]}. {it['why']}"
        if r.get("not_sure"):
            st.info("You weren't sure. " + head)
        else:
            (st.success if r["correct"] else st.warning)(("Right. " if r["correct"] else "Worth another look. ") + head)


def _baseline_result(res: dict, items: list[dict]) -> None:
    """Score and calibration right away; answer explanations only if the learner chooses them (autonomy),
    with the trade-off stated, and the choice logged because it can affect the progress-check gain."""
    fb, a = COURSE["baseline_feedback"], assess()
    c1, c2, c3 = st.columns(3)
    c1.metric("Your baseline", f"{res['n_correct']} of {res['n_total']}")
    if res.get("estimate") is not None:
        c2.metric("Your estimate", f"{res['estimate']} of {res['n_total']}")
    c3.metric("\"Not sure\"", res["n_not_sure"])
    if msg := S.estimate_message(res.get("estimate"), res["n_correct"], res["n_total"]):
        st.write(msg)
    st.caption("A low starting score is normal: these are the ideas the course teaches. \"Not sure\" is useful "
               "information, not a mistake.")
    weak = res["n_correct"] <= res["n_total"] // 2 or res["n_not_sure"] >= 4
    st.markdown(fb["suggest_primer"] if weak else fb["suggest_skip"])
    with st.container(border=True):
        st.markdown(f"**{fb['prompt']}**")
        st.caption(fb["tradeoff"])
        if not a.get("pre_feedback"):
            if st.button(fb["button"], key="pre_show_feedback"):
                a["pre_feedback"] = True
                log("course", "pre", "baseline_feedback_viewed", n_correct=res["n_correct"])
                st.rerun()
        else:
            _explanations(res["results"], items)


def transfer_page() -> None:
    """Transfer task in a new context (Instant Credit Line Increase): plan (LO2), read (LO3), decide (LO4)."""
    cfg, a = COURSE["transfer"], assess()
    st.title(TRANSFER_PAGE)
    design_note("transfer")
    st.subheader(cfg["title"])
    with st.container(border=True):
        st.write(cfg["memo"])
    done = "transfer" in a
    st.markdown(f"**{cfg['plan_intro']}**")
    for p in cfg["plan"]:
        st.radio(p["label"], balanced_order(len(p["options"]), p["answer"], 3 * list(cfg["plan"]).index(p) + 1),
                 index=None,
                 key=f"tr_plan_{p['id']}", disabled=done, format_func=lambda k, o=p["options"]: o[k])
    st.markdown(f"**{cfg['review_intro']}**")
    choices = list(ISSUES) + ["none"]
    names = {**ISSUES, "none": "Nothing misleading here"}
    patterns_expander(st)
    for ch in cfg["charts"]:
        st.markdown(f"*{ch['title']}*")
        st.plotly_chart(_primer_figure(ch), key=f"tr_chart_{ch['id']}",
                        config={"displayModeBar": False, "staticPlot": True}, alt=ch["title"])
        st.selectbox("Which pattern best explains this chart?", choices, index=None, format_func=names.get,
                     placeholder="Choose a pattern", key=f"tr_ch_{ch['id']}", disabled=done)
    st.markdown(f"**Part C. {cfg['decision_q']}**")
    st.radio("Your recommendation", list(DECISIONS), format_func=DECISIONS.get, index=None, key="tr_dec",
             disabled=done)
    if not done:
        st.button("Fill in sentence starters", key="tr_starters",
                  on_click=lambda: st.session_state.update(tr_rat=plain(C.md(COMMON["sentence_starters"]))))
        st.text_area(cfg["rationale_prompt"], key="tr_rat", height=120)
        st.radio("Which level fits your rationale?", [1, 2, 3, 4], index=None, key="tr_self",
                 format_func=lambda lv: f"{lv}. {COMMON['self_levels'][lv - 1]}")
        if st.button("Submit", type="primary", key="tr_submit"):
            plan = {p["id"]: st.session_state.get(f"tr_plan_{p['id']}") for p in cfg["plan"]}
            charts = {ch["id"]: st.session_state.get(f"tr_ch_{ch['id']}") for ch in cfg["charts"]}
            text = st.session_state.get("tr_rat") or ""
            missing = [k for k, v in {**plan, **charts}.items() if v is None]
            if missing or not st.session_state.get("tr_dec") or st.session_state.get("tr_self") is None:
                st.warning("Answer every part, choose a recommendation, and rate your rationale first.")
            elif S.word_count(text) < MIN_WORDS or "[" in text:
                st.warning(f"Write at least {MIN_WORDS} words of your own (replace any bracketed starters).")
            else:
                plan_idx = {p["id"]: plan[p["id"]] for p in cfg["plan"]}
                res = S.score_transfer(plan_idx, charts, st.session_state["tr_dec"], cfg)
                res.update(rationale=text, self_level=st.session_state["tr_self"])
                a["transfer"] = res
                log("course", "transfer", "transfer_submitted", plan=plan_idx, charts=charts,
                    decision=st.session_state["tr_dec"], rationale=text, self_level=res["self_level"],
                    n_correct=res["n_correct"], n_total=res["n_total"], by_lo=res["by_lo"])
                st.rerun()
        return
    res = a["transfer"]
    st.divider()
    st.subheader("How you did")
    st.metric("Auto-scored parts", f"{res['n_correct']} of {res['n_total']}",
              help="Your written rationale is scored separately by a reviewer, with the same rubric as the scenarios.")
    for p, r in zip(cfg["plan"], res["plan"]):
        (st.success if r["correct"] else st.warning)(
            f"**{p['label']}:** {p['options'][p['answer']]}. {p['why']}")
    for ch, r in zip(cfg["charts"], res["charts"]):
        (st.success if r["correct"] else st.warning)(f"**{ch['title']}:** {names[ch['answer']]}. {ch['why']}")
    (st.success if res["decision_correct"] else st.warning)(
        f"**Recommendation:** {DECISIONS[cfg['decision_answer']]}. {cfg['decision_why']}")
    st.markdown(f"**Your rationale** (rated level {res['self_level']} by you):  \n{res['rationale']}")
    st.button(f"Next: {REFLECT_PAGE}", type="primary", key="tr_next", on_click=_go(REFLECT_PAGE))


def reflect_page() -> None:
    st.title(REFLECT_PAGE)
    design_note("reflect")
    a = assess()
    if "reflect" in a:
        st.success("Thank you. Here are your results.")
        _course_results()
        st.subheader("Take it with you")
        _checklist_button("dl_checklist_reflect")
        st.download_button("Download activity log (CSV)", to_csv(), "metric_lab_log.csv", "text/csv",
                           key="dl_reflect")
        st.button("See all results, including each scenario", key="ref_next", on_click=_go("My results"))
        return
    with st.form("reflect"):
        for q in COURSE["reflect"]:
            k = f"ref_{q['id']}"
            if q["type"] == "choice":
                st.radio(q["q"], q["options"], index=None, key=k)
            elif q["type"] == "text":
                st.text_input(q["q"], key=k)
            else:
                st.radio(q["q"], [1, 2, 3, 4, 5], index=None, horizontal=True, key=k,
                         help=f"1 = {q['low']}, 5 = {q['high']}")
        sent = st.form_submit_button("Submit", type="primary")
    if sent:
        ans = {q["id"]: st.session_state.get(f"ref_{q['id']}") for q in COURSE["reflect"]}
        a["reflect"] = ans
        log("course", "reflect", "reflection_submitted", **ans)
        st.rerun()


def _course_results() -> None:
    a = assess()
    st.subheader("Baseline and progress")
    if not a:
        st.caption("Take the baseline and progress checks and the transfer task to see your progress here.")
        return
    rows = []
    for lo, text in COURSE["outcomes"].items():
        def cell(key):
            res = a.get(key)
            if not res or lo not in res["by_lo"]:
                return ""
            c, t = res["by_lo"][lo]
            return f"{c}/{t}"
        rows.append([text, cell("pre"), cell("post"), cell("transfer")])
    st.table(pd.DataFrame(rows, columns=["Learning outcome", "Baseline", "Progress", "Apply it"]).set_index(
        "Learning outcome"))
    pre, post = a.get("pre"), a.get("post")
    if pre and post:
        st.write(f"Checks: **{pre['n_correct']} of 12 at baseline, {post['n_correct']} of 12 at progress check** "
                 f"({post['n_correct'] - pre['n_correct']:+d}).")
    if t := a.get("transfer"):
        st.write(f"Apply it: **{t['n_correct']} of {t['n_total']}** auto-scored parts; your rationale awaits a "
                 "reviewer's rating.")
    if post and a.get("transfer"):
        st.button(f"See explanations for every {POST_PAGE.lower()} question", key="res_post_expl", on_click=_go(POST_PAGE))
        _misconceptions(pre, post)


def _misconceptions(pre: dict | None, post: dict) -> None:
    """Name the misconceptions behind wrong answers, before and after, instead of only a score. Shown only once
    the transfer task is done, like the answer explanations, so it cannot cue that task."""
    st.subheader("Misconceptions to watch")
    st.caption("Each wrong answer on the baseline and progress checks reflects a common misconception. \"I'm not sure\" answers "
               "are not counted.")
    labels = COURSE["misconceptions"]
    before, after = (pre or {}).get("misconceptions", {}), post.get("misconceptions", {})
    seen = [m for m in labels if m in before or m in after]
    if not seen:
        st.success(f"None of your answers on the {POST_PAGE.lower()} reflected a common misconception.")
        return
    rows = [[labels[m]["label"], len(before.get(m, [])) if pre else "", len(after.get(m, []))] for m in seen]
    st.table(pd.DataFrame(rows, columns=["Misconception", "Baseline", "Progress"]).set_index("Misconception"))
    for m in seen:
        if m in after:
            st.warning(f"**{labels[m]['label']}.** {labels[m]['explain']}")
    if gone := [labels[m]["label"] for m in seen if m in before and m not in after]:
        st.success(f"Not seen on your {POST_PAGE.lower()}: " + "; ".join(gone) + ".")


CHECKLIST_PDF = Path(__file__).parent / "docs" / "Launch_Review_Checklist.pdf"


def _checklist_button(key: str) -> None:
    """The checklist PDF is built from course.json by generator/make_checklist.py; Markdown is the fallback."""
    if CHECKLIST_PDF.exists():
        data, name, mime = CHECKLIST_PDF.read_bytes(), "Launch_Review_Checklist.pdf", "application/pdf"
    else:
        data, name, mime = S.checklist_markdown(COURSE["checklist"]), "launch_review_checklist.md", "text/markdown"
    st.download_button("Download the launch review checklist (PDF)", data, name, mime, key=key,
                       help="Two pages: checklists, a pattern reference, a measurement plan template and a "
                            "decision guide for your next real launch review.")


def main() -> None:
    page = sidebar()
    if page == "Start here":
        if arm() == "guide":   # a one-line "x() if c else y()" is printed as "None" by Streamlit magic
            guide_start_page()
        else:
            start_page()
    elif page == GUIDE_PAGE:
        guide_page()
    elif page == PRIMER_PAGE:
        primer_page()
    elif page == PRE_PAGE:
        check_page("pre")
    elif page == POST_PAGE:
        check_page("post")
    elif page == TRANSFER_PAGE:
        transfer_page()
    elif page == REFLECT_PAGE:
        reflect_page()
    elif page == "My results":
        results_page()
    else:
        scenario_page(next(s for s in C.scenarios() if s["title"] == page))


main()
