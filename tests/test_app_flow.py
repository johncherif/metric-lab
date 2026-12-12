"""End-to-end run through every scenario using Streamlit's AppTest harness."""
import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "streamlit_app.py")
SCENARIOS = sorted((json.loads(p.read_text()) for p in (ROOT / "content").glob("scenario*.json")),
                   key=lambda s: s["order"])


def _btn(at, key):
    return next(b for b in at.button if b.key == key)


def _has_btn(at, key):
    return any(b.key == key for b in at.button)


def _key(sid):
    return json.loads((ROOT / "data" / f"{sid}_key.json").read_text())["traps"]


def _add_flag(at, sid, chart, weeks, issue):
    at.selectbox(key=f"{sid}_f_chart").set_value(chart)
    at.selectbox(key=f"{sid}_f_w0").set_value(weeks[0])
    at.selectbox(key=f"{sid}_f_w1").set_value(weeks[1])
    at.selectbox(key=f"{sid}_f_issue").set_value(issue)
    at.run()
    _btn(at, f"{sid}_add").click().run()
    assert not at.exception


@pytest.mark.parametrize("sc", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_full_scenario_flow(sc):
    sid = sc["id"]
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    at.sidebar.radio(key="page").set_value(sc["title"]).run()

    # Briefing: objectives and plain-language summary shown; first impression required; recall check
    assert any("In this scenario you will" in m.value for m in at.markdown)
    assert any("In plain words" in i.value for i in at.info)
    _btn(at, f"{sid}_go_metrics").click().run()
    assert any("first impression" in w.value for w in at.warning)
    at.radio(key=f"{sid}_fi").set_value("mixed").run()
    if sc.get("retrieval"):
        _btn(at, f"{sid}_go_metrics").click().run()
        assert any("recall" in w.value for w in at.warning)
        for i, q in enumerate(sc["retrieval"]):
            at.radio(key=f"{sid}_rq_{i}").set_value(q["answer"])
        at.run()
        _btn(at, f"{sid}_rq_check").click().run()
        assert sum("Correct." in s.value for s in at.success) == len(sc["retrieval"])
    _btn(at, f"{sid}_go_metrics").click().run()
    assert not at.exception

    # Stage 1a: sort the six metrics correctly
    roles = {m["name"]: m["role"] for m in sc["metrics"]}
    sort_radios = [r for r in at.radio if r.key and r.key.startswith(f"{sid}_m_")]
    assert len(sort_radios) == 6
    for r in sort_radios:
        r.set_value(roles[r.label])
    at.run()
    _btn(at, f"{sid}_check").click().run()
    assert any("6 of 6" in m.value for m in at.metric)

    # Stage 1b: Define it (one deliberate mistake on the denominator)
    d = sc["define_it"]
    for key, part in d["parts"].items():
        val = part["correct"]
        if key == "den":
            val = next(o for o in part["options"] if o != part["correct"])
        at.selectbox(key=f"{sid}_def_{key}").set_value(val)
    at.text_input(key=f"{sid}_def_guard").input("Opt-out rate, to make sure growth is not annoying customers").run()
    _btn(at, f"{sid}_def_check").click().run()
    assert not at.exception
    assert any("A better choice is" in e.value for e in at.warning)
    assert sum(1 for s in at.success if s.value.startswith("**")) >= len(d["parts"]) - 1
    _btn(at, f"{sid}_go_dash").click().run()
    assert not at.exception

    # Stage 2: no per-flag confidence; issue type required; one coverage question before submit
    traps = _key(sid)
    assert not any(r.key == f"{sid}_f_conf" for r in at.radio)
    at.selectbox(key=f"{sid}_f_issue").set_value(traps[0]["issue"]).run()
    _btn(at, f"{sid}_add").click().run()
    assert any("Mark the weeks" in w.value for w in at.warning)     # no default week range

    if sc["support"]["hints"]:                                  # available before any attempt
        assert any("first look" in c.value for c in at.caption)
        _btn(at, f"{sid}_hint").click().run()
        assert any(i.value.startswith("Hint:") for i in at.info)
    else:
        assert not _has_btn(at, f"{sid}_hint")

    for t in traps:
        _add_flag(at, sid, t["charts"][0], tuple(t["weeks"]), t["issue"])
    clear = next((c["id"], (w, w)) for c in sc["charts"] for w in range(1, 13)
                 if not any(c["id"] in t["charts"] and t["weeks"][0] <= w <= t["weeks"][1] for t in traps))
    _add_flag(at, sid, clear[0], clear[1], "novelty")
    t0 = traps[0]
    _add_flag(at, sid, t0["charts"][-1], tuple(t0["weeks"]), t0["issue"])

    _btn(at, f"{sid}_submit").click().run()
    assert any("found every issue" in w.value for w in at.warning)
    at.radio(key=f"{sid}_cov").set_value(80).run()
    _btn(at, f"{sid}_submit").click().run()
    assert not at.exception
    assert any(f"{len(traps)} of {len(traps)}" in m.value for m in at.metric)
    assert any("Same as another observation" in m.value for m in list(at.info) + list(at.warning))
    assert any("Not supported by the data" in e.value for e in at.warning)
    assert any("Checks to run on any dashboard" in m.value for m in at.markdown)
    assert any("sure you had spotted everything" in m.value for m in at.markdown)
    if sc["support"]["walkthrough_traps"]:
        assert any("Spotted on your own" in c.value for c in at.caption)
    _btn(at, f"{sid}_go_dec").click().run()

    # Stage 3: findings panel, validation, full answer, exemplars, rubric
    assert any("What the dashboard showed" in m.value for m in at.markdown)
    _btn(at, f"{sid}_dec_submit").click().run()
    assert any("Before submitting" in w.value for w in at.warning)
    best = max(sc["decision"]["options"], key=lambda k: sc["decision"]["options"][k]["score"])
    at.radio(key=f"{sid}_dec").set_value(best)
    for eid in sc["decision"]["required_evidence"]:
        at.checkbox(key=f"{sid}_ev_{eid}").check()
    _btn(at, f"{sid}_starters").click().run()                  # starters fill the box but must be edited
    assert "[" in at.text_area(key=f"{sid}_rat").value
    _btn(at, f"{sid}_dec_submit").click().run()
    assert any("bracketed" in w.value for w in at.warning)
    at.text_area(key=f"{sid}_rat").input(" ".join(["word"] * 20))
    at.run()
    _btn(at, f"{sid}_dec_submit").click().run()
    assert not at.exception
    assert any("expert" in s.value.lower() for s in at.success)
    assert any("SOLO" in c.value for c in at.caption)
    _btn(at, f"{sid}_self_save").click().run()
    assert any("Choose the level" in w.value for w in at.warning)
    at.radio(key=f"{sid}_self").set_value(4).run()
    _btn(at, f"{sid}_self_save").click().run()
    assert not at.exception
    assert any(m.label == "Decision" for m in at.metric)
    assert any("Before and after" in m.value for m in at.markdown)
    assert any("consistent" in i.value for i in at.info)       # full marks earned, top self-rating

    events = at.session_state["events"]
    kinds = {e["event"] for e in events}
    assert {"first_impression", "sort_checked", "definition_checked", "flag_added", "flags_submitted",
            "decision_submitted", "self_assessment", "stage_time"} <= kinds
    if sc.get("retrieval"):
        assert "retrieval_checked" in kinds

    nxt = [b for b in at.button if b.key == f"{sid}_next"]
    assert nxt                                                   # every scenario offers a next step
    nxt[0].click().run()
    assert at.sidebar.radio(key="page").value != sc["title"]
    if sc is SCENARIOS[-1]:
        assert at.sidebar.radio(key="page").value == "Progress check"
    if True:
        at.sidebar.radio(key="page").set_value(sc["title"]).run()

    _btn(at, f"{sid}_restart").click().run()
    assert not at.exception
    assert _has_btn(at, f"{sid}_go_metrics")


def test_submit_with_no_flags_requires_confirmation():
    sc = SCENARIOS[0]
    sid = sc["id"]
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    assert _btn(at, f"{sid}_submit").disabled
    at.checkbox(key=f"{sid}_none_ok").check()
    at.radio(key=f"{sid}_cov").set_value(50).run()
    _btn(at, f"{sid}_submit").click().run()
    assert not at.exception
    assert any("did not record any observations" in m.value for m in at.markdown)


def test_primer_lessons_and_checks():
    at = AppTest.from_file(APP, default_timeout=30).run()
    _btn(at, "start_primer").click().run()
    assert at.sidebar.radio(key="page").value == "Learn the basics"
    primer = json.loads((ROOT / "content" / "primer.json").read_text())
    assert len(at.expander) >= len(primer["lessons"])
    les = primer["lessons"][1]
    at.radio(key=f"primer_q_{les['id']}").set_value(les["check"]["answer"]).run()
    assert any(s.value.startswith("Yes.") for s in at.success)
    assert at.session_state["primer_checks"] == {les["id"]: True}
    _btn(at, "primer_next").click().run()
    assert at.sidebar.radio(key="page").value == SCENARIOS[0]["title"]


def test_every_issue_type_has_a_lesson():
    primer = json.loads((ROOT / "content" / "primer.json").read_text())
    common = json.loads((ROOT / "content" / "common.json").read_text())
    covered = {i for l in primer["lessons"] for i in l["issue_types"]}
    assert set(common["issue_types"]) <= covered
    for l in primer["lessons"]:
        assert 0 <= l["check"]["answer"] < len(l["check"]["options"])


def test_start_page_uses_proposal_branding():
    at = AppTest.from_file(APP, default_timeout=30).run()
    text = " ".join(m.value for m in at.markdown)
    assert "JT Morgan" in text and "JT FlexBuy" in text and "Harborline" not in text
    assert "flywheel" in " ".join(h.value for h in at.subheader).lower()


def test_results_do_not_count_walkthrough_finds_as_shown():
    sc = SCENARIOS[0]
    sid = sc["id"]
    traps = _key(sid)
    guided = sc["support"]["walkthrough_traps"][0]
    t = next(t for t in traps if t["id"] == guided)
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    _add_flag(at, sid, t["charts"][0], tuple(t["weeks"]), t["issue"])
    at.radio(key=f"{sid}_cov").set_value(90).run()
    _btn(at, f"{sid}_submit").click().run()
    at.session_state[f"sc_{sid}"]["stage"] = "summary"
    at.session_state[f"sc_{sid}"]["sort"] = {"n_correct": 6, "n_total": 6}
    at.session_state[f"sc_{sid}"]["define"] = {"n_correct": 3, "n_total": 3}
    at.sidebar.radio(key="page").set_value("My results").run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Ideas you have shown" not in text


def test_dashboard_layout_panel_status_and_review_tabs():
    sc = SCENARIOS[0]
    sid = sc["id"]
    traps = _key(sid)
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    assert any("No weeks selected yet" in c.value for c in at.caption)        # status visible in the panel
    assert not at.tabs                                                        # no tabs before submitting
    t = traps[-1]
    _add_flag(at, sid, t["charts"][0], tuple(t["weeks"]), t["issue"])
    at.radio(key=f"{sid}_cov").set_value(70).run()
    _btn(at, f"{sid}_submit").click().run()
    assert not at.exception
    assert [tab.label for tab in at.tabs] == ["Your review", "Charts with answers marked"]
    assert any(w.value.startswith("**Missed:") for w in at.warning)            # misses are amber, not red
    assert not at.error


def test_selection_confirmation_is_shown_as_toast():
    import importlib.util, sys
    sc = SCENARIOS[0]
    sid = sc["id"]
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    cid = sc["charts"][1]["id"]
    key = f"{sid}_chart_{cid}_0"
    # Simulate the Plotly selection payload the callback reads, then the rerun it triggers.
    at.session_state[key] = {"selection": {"box": [{"x": [4.6, 12.3]}], "points": []}}
    at.session_state[f"{sid}_f_chart"] = cid
    at.session_state[f"{sid}_f_w0"], at.session_state[f"{sid}_f_w1"] = 5, 12
    at.session_state[f"{sid}_sel_msg"] = "Selected weeks 5–12"
    at.run()
    assert not at.exception
    assert any("Selected weeks 5–12" in t.value for t in at.toast)
    assert not any("No weeks selected yet" in c.value for c in at.caption)


def test_partial_is_shown_as_spotted_with_room_to_improve():
    sc = next(s for s in SCENARIOS if s["id"] == "scenario3")
    sid = sc["id"]
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    assert _has_btn(at, f"{sid}_hint")                                  # Scenario 3 now offers hints
    cann = next(t for t in _key(sid) if t["id"] == "s3_cannibal")
    lag = next(t for t in _key(sid) if t["id"] == "s3_lagging")
    _add_flag(at, sid, cann["charts"][0], tuple(cann["weeks"]), "guardrail")   # right place, other name
    _add_flag(at, sid, lag["charts"][0], tuple(lag["weeks"]), "guardrail")     # accepted alternative
    at.radio(key=f"{sid}_cov").set_value(80).run()
    _btn(at, f"{sid}_submit").click().run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Issues spotted"] == "2 of 2" and metrics["Named precisely"] == "1 of 2"
    assert any(i.value.startswith("**Spotted:**") and "Room to improve" in i.value for i in at.info)
    assert any("default rate is a guardrail" in s.value for s in at.success)


def test_products_reference_available_during_exercises():
    sc = SCENARIOS[0]
    sid = sc["id"]
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.radio(key="page").set_value(sc["title"]).run()
    at.session_state[f"sc_{sid}"]["stage"] = "dashboard"
    at.run()
    labels = [e.label for e in at.expander]
    assert labels.count("The three JT FlexBuy products") >= 2          # sidebar and dashboard
    assert "What do these patterns mean?" in labels and "How to read these charts" in labels


# ---------------- Milestone 3: the full course path inside the app
COURSE = json.loads((ROOT / "content" / "course.json").read_text())


def _goto(at, page):
    at.sidebar.radio(key="page").set_value(page).run()


def _answer_check(at, form, right=True):
    for it in COURSE["forms"][form]:
        at.radio(key=f"{form}_{it['id']}").set_value(it["answer"] if right else len(it["options"]))
    at.radio(key=f"{form}_estimate").set_value(6)


def test_full_course_path_pre_post_transfer_reflect():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["order"] = "AB"                     # Form A before, Form B after
    at.run()
    pages = at.sidebar.radio(key="page").options
    assert pages[:3] == ["Start here", "Baseline check", "Learn the basics"]
    assert pages[-4:] == ["Progress check", "Apply it: a new feature", "Reflect", "My results"]
    assert len([b for b in at.button if b.key and b.key.startswith("path_")]) == len(COURSE["path"])

    # pre-check: everything "not sure"; no answers revealed
    _goto(at, "Baseline check")
    at.button[0].click().run()                          # submit with nothing answered
    assert any("Answer every question" in w.value for w in at.warning)
    _answer_check(at, "pre", right=False)
    at.button[0].click().run()
    assert not at.exception
    m = {x.label: x.value for x in at.metric}
    assert m["Your baseline"] == "0 of 12" and m["Your estimate"].endswith("of 12") and m['"Not sure"'] == "12"
    assert any("Learn the basics" in md.value and "Suggested" in md.value for md in at.markdown)
    assert not any("Worth another look" in w.value for w in at.warning)      # explanations only on request

    # post-check: all right, with before/after comparison and per-item feedback
    _goto(at, "Progress check")
    _answer_check(at, "post", right=True)
    at.button[0].click().run()
    m = {x.label: x.value for x in at.metric}
    assert m["Progress"] == "12 of 12" and m["Baseline"] == "0 of 12" and m["Change"] == "+12"
    assert any("Confidence" in md.value or "more than you gave" in md.value for md in at.markdown)
    # explanations stay hidden until the transfer task is done (they would cue it)
    assert any("unlock after you finish" in i.value for i in at.info)
    assert not any(s.value.startswith("Right. ") for s in at.success)

    # transfer task
    _goto(at, "Apply it: a new feature")
    tr = COURSE["transfer"]
    for p in tr["plan"]:
        at.radio(key=f"tr_plan_{p['id']}").set_value(p["answer"])
    for ch in tr["charts"]:
        at.selectbox(key=f"tr_ch_{ch['id']}").set_value(ch["answer"])
    at.radio(key="tr_dec").set_value(tr["decision_answer"])
    at.radio(key="tr_self").set_value(3)
    at.text_area(key="tr_rat").input("too short").run()
    _btn(at, "tr_submit").click().run()
    assert any("at least" in w.value for w in at.warning)
    at.text_area(key="tr_rat").input(" ".join(["word"] * 20)).run()
    _btn(at, "tr_submit").click().run()
    assert not at.exception
    assert {x.label: x.value for x in at.metric}["Auto-scored parts"] == "8 of 8"

    # explanations now available
    _goto(at, "Progress check")
    assert sum(s.value.startswith("Right. ") for s in at.success) == 12

    # reflection
    _goto(at, "Reflect")
    for q in COURSE["reflect"]:
        if q["type"] == "choice":
            at.radio(key=f"ref_{q['id']}").set_value(q["options"][0])
        elif q["type"] == "scale":
            at.radio(key=f"ref_{q['id']}").set_value(4)
        else:
            at.text_input(key=f"ref_{q['id']}").input("Check the denominator")
    at.run()
    at.button[0].click().run()
    assert any("Thank you" in s.value for s in at.success)
    # results appear right there, without moving to another page
    assert any("Baseline and progress" in h.value for h in at.subheader)
    assert any(d.label.startswith("Download the launch review checklist") for d in at.get("download_button"))

    # results and log
    _goto(at, "My results")
    assert not at.exception
    assert any("0 of 12 at baseline, 12 of 12 at progress check" in md.value for md in at.markdown)
    # all "not sure" before, all right after: no misconceptions either time
    assert any("Misconceptions to watch" in h.value for h in at.subheader)
    assert any("None of your answers" in x.value for x in at.success)
    events = [e["event"] for e in at.session_state["events"]]
    for ev in ("check_submitted", "transfer_submitted", "reflection_submitted"):
        assert ev in events


def test_course_content_integrity():
    common = json.loads((ROOT / "content" / "common.json").read_text())
    pre, post = COURSE["forms"]["pre"], COURSE["forms"]["post"]
    assert len(pre) == len(post) == 12
    for a, b in zip(pre, post):                          # parallel forms: same outcome and concept, item by item
        assert (a["id"], a["lo"], a["concept"]) == (b["id"], b["lo"], b["concept"])
        assert a["q"] != b["q"]
        for it in (a, b):
            assert 0 <= it["answer"] < len(it["options"])
    tr = COURSE["transfer"]
    for ch in tr["charts"]:
        assert ch["answer"] in list(common["issue_types"]) + ["none"]
    assert tr["decision_answer"] in common["decisions"]
    pages = {"Baseline check", "Learn the basics", "Scenario 1: Adoption", "Progress check",
             "Apply it: a new feature", "Reflect"}
    assert {p["page"] for p in COURSE["path"]} <= pages


def test_misconception_tags_cover_every_distractor():
    labels = COURSE["misconceptions"]
    for form in ("pre", "post"):
        for it in COURSE["forms"][form]:
            tags = it["misconception"]
            wrong = {str(i) for i in range(len(it["options"])) if i != it["answer"]}
            assert set(tags) == wrong, (form, it["id"])
            assert set(tags.values()) <= set(labels)
    for key in ("adoption", "volume", "no_losses"):           # the three misconceptions in the proposal
        assert key in labels


def test_results_name_misconceptions_and_offer_checklist():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["order"] = "AB"
    at.run()
    _goto(at, "Baseline check")
    for it in COURSE["forms"]["pre"]:                          # first wrong option everywhere
        wrong = next(i for i in range(len(it["options"])) if i != it["answer"])
        at.radio(key=f"pre_{it['id']}").set_value(wrong)
    at.radio(key="pre_estimate").set_value(10)
    at.button[0].click().run()
    held = at.session_state["assess"]["pre"]["misconceptions"]
    assert "adoption" in held and "no_losses" in held
    _goto(at, "Progress check")
    _answer_check(at, "post", right=True)
    at.button[0].click().run()
    _goto(at, "My results")
    assert not any("Misconceptions to watch" in h.value for h in at.subheader)   # hidden until transfer is done
    at.session_state["assess"]["transfer"] = {"n_correct": 8, "n_total": 8, "by_lo": {}}
    _goto(at, "Start here")
    _goto(at, "My results")
    assert any("Misconceptions to watch" in h.value for h in at.subheader)
    assert any("Not seen on your progress check" in x.value for x in at.success)
    assert any(d.label == "Download the launch review checklist (PDF)" for d in at.get("download_button"))
    ev = [e for e in at.session_state["events"] if e["event"] == "check_submitted"][0]
    assert '"misconceptions"' in ev["detail"]


def test_answer_positions_are_not_a_cue():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["order"] = "AB"                     # Form A in the before slot
    at.run()
    _goto(at, "Baseline check")
    positions = []
    for it in COURSE["forms"]["pre"]:
        opts = [o.replace("\\$", "$") for o in at.radio(key=f"pre_{it['id']}").options]
        positions.append(opts.index(it["options"][it["answer"]]))
        assert opts[-1] == COURSE["not_sure"]
    assert len(set(positions)) >= 2 and max(positions.count(p) for p in set(positions)) <= 8


def test_guide_arm_replaces_scenarios_and_logs_arm():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["arm"] = "guide"
    at.run()
    pages = at.sidebar.radio(key="page").options
    assert "Read the guide" in pages and not any(p.startswith("Scenario") for p in pages)
    assert "Learn the basics" not in pages                     # primer content is inside the guide instead
    _goto(at, "Read the guide")
    assert not at.exception and len(at.markdown) > 10
    _btn(at, "guide_done_btn").click().run()
    assert at.sidebar.radio(key="page").value == "Progress check"
    events = [(e["event"], e["detail"]) for e in at.session_state["events"]]
    assert ("arm_assigned", '{"arm": "guide"}') in events
    assert any(e == "guide_finished" for e, _ in events)


def test_default_arm_is_lab():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert any(p.startswith("Scenario") for p in at.sidebar.radio(key="page").options)
    assert ("arm_assigned", '{"arm": "lab"}') in [(e["event"], e["detail"]) for e in at.session_state["events"]]


def test_no_stray_none_on_start_pages():
    for arm_value in (None, "guide"):
        at = AppTest.from_file(APP, default_timeout=30)
        if arm_value:
            at.query_params["arm"] = arm_value
        at.run()
        assert not any(m.value.strip("` \n") == "None" for m in at.markdown)   # magic renders `None`


def test_quick_check_forms_are_counterbalanced_and_logged():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["order"] = "BA"
    at.run()
    _goto(at, "Baseline check")
    first_b = COURSE["forms"]["post"][0]
    assert any(r.key == f"pre_{first_b['id']}" and first_b["q"][:30] in r.label.replace("\\$", "$")
               for r in at.radio)                     # the before slot shows Form B
    for it in COURSE["forms"]["post"]:
        at.radio(key=f"pre_{it['id']}").set_value(it["answer"])
    at.radio(key="pre_estimate").set_value(12)
    at.button[0].click().run()
    assert at.session_state["assess"]["pre"]["n_correct"] == 12   # scored against Form B's key
    events = [(e["event"], e["detail"]) for e in at.session_state["events"]]
    assert ("form_order_assigned", '{"order": "BA"}') in events
    assert any(e == "check_submitted" and '"form_version": "B"' in d for e, d in events)


def test_form_order_is_random_without_a_link_parameter():
    seen = {AppTest.from_file(APP, default_timeout=30).run().session_state["form_order"] for _ in range(12)}
    assert seen == {"AB", "BA"}


def test_design_notes_off_by_default_and_on_with_toggle_or_link():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not any("Design note." in i.value for i in at.info)
    at.toggle(key="design_notes").set_value(True).run()
    assert any("Design note." in i.value and "Advance organizer" in i.value for i in at.info)
    for page in ("Baseline check", "Scenario 1: Adoption", "Apply it: a new feature", "My results"):
        _goto(at, page)
        assert any("Design note." in i.value for i in at.info), page
    at2 = AppTest.from_file(APP, default_timeout=30)
    at2.query_params["notes"] = "1"
    at2.run()
    assert any("Design note." in i.value for i in at2.info)


def test_every_design_note_key_is_used():
    src = Path(APP).read_text()
    keys = set(COURSE["design_notes"]) - {"intro"}
    used = set(re.findall(r'design_note\("([a-z_]+)"', src)) | {f"dashboard_{s['id']}" for s in SCENARIOS}
    used |= {"check_pre", "check_post"}
    assert keys <= used, keys - used


def test_baseline_explanations_are_optional_and_logged():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["order"] = "AB"
    at.run()
    _goto(at, "Baseline check")
    _answer_check(at, "pre", right=True)
    at.button[0].click().run()
    assert {x.label: x.value for x in at.metric}["Your baseline"] == "12 of 12"
    assert any("go straight to" in md.value for md in at.markdown)              # strong start: skip suggested
    assert not any(x.value.startswith("Right. ") for x in at.success)
    _btn(at, "pre_show_feedback").click().run()
    assert sum(x.value.startswith("Right. ") for x in at.success) == 12
    assert "baseline_feedback_viewed" in {e["event"] for e in at.session_state["events"]}


def test_chart_labels_do_not_share_a_corner():
    from metric_lab.charts import SHADE
    assert SHADE["guide"][2] != SHADE["pending"][2]
    assert SHADE["found"][2] != SHADE["missed"][2]


def test_checklist_pdf_is_built():
    pdf = ROOT / "docs" / "Launch_Review_Checklist.pdf"
    data = pdf.read_bytes()
    assert data[:4] == b"%PDF" and len(data) > 10_000
    assert COURSE["checklist"]["title"].encode() in data          # document title is stored in the metadata
