"""Pure scoring functions for Metric Lab (no Streamlit imports, so they are unit-testable).

Design notes (each one is an edge case found while building):
  * A flag only matches a trap if MOST of the flag lies inside the trap's weeks
    (MIN_INSIDE_SHARE). Otherwise one flag covering weeks 1-12 would "find" every trap. Raised from
    0.5 to 0.75 after live testing: an untouched form (weeks 1-12) was credited on a weeks 5-12 trap.
  * Each trap can be credited once. Extra flags on an already-found trap are
    labelled "duplicate" and are not counted as false alarms or as correct.
  * When a flag overlaps several traps on the same chart, it is matched to the trap
    with the same issue type first, then to the one it overlaps most.
  * Calibration is undefined with no flags, so it returns None rather than 0, and the
    feedback message refuses to judge calibration from a single flag.
"""
from __future__ import annotations

from dataclasses import dataclass, field

MIN_INSIDE_SHARE = 0.75  # most of a flag must fall inside the trap (0.5 let a default weeks 1-12 flag match a 5-12 trap)
SCORE_VALUE = {"correct": 1.0, "partial": 0.5, "false_alarm": 0.0, "duplicate": None}


# ---------------------------------------------------------------- Stage 1
def score_sorting(answers: dict[str, str], metrics: list[dict]) -> dict:
    """answers maps metric name -> chosen role. Unanswered metrics count as wrong."""
    results = []
    for m in metrics:
        chosen = answers.get(m["name"])
        results.append({"name": m["name"], "chosen": chosen, "correct_role": m["role"],
                        "correct": chosen == m["role"], "feedback": m["feedback"]})
    n_correct = sum(r["correct"] for r in results)
    return {"results": results, "n_correct": n_correct, "n_total": len(metrics),
            "score": n_correct / len(metrics) if metrics else 0.0}


# ---------------------------------------------------------------- Stage 2
@dataclass
class Flag:
    chart: str
    weeks: tuple[int, int]
    issue: str
    confidence: int | None = None  # per-flag confidence was dropped after Milestone 1 peer feedback
    meta: dict = field(default_factory=dict)

    def normalized(self) -> "Flag":
        a, b = sorted(int(w) for w in self.weeks)
        conf = None if self.confidence is None else int(self.confidence)
        return Flag(self.chart, (a, b), self.issue, conf, self.meta)


def _overlap(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Number of whole weeks shared by two inclusive week ranges."""
    return max(0, min(a[1], b[1]) - max(a[0], b[0]) + 1)


def accepts(trap: dict, issue: str) -> bool:
    """A trap's main pattern, plus any alternative that is also a fair reading of the data. Example: the
    first-payment default rate is itself a guardrail (the sorting step says so), so "a guardrail is getting
    worse" is accepted there alongside "lagging indicator" (learner feedback, Nov 15)."""
    return issue == trap["issue"] or issue in trap.get("also_accept", [])


def match_flag(flag: Flag, traps: list[dict]) -> tuple[dict | None, int]:
    """Return (trap, overlap_weeks) for the best qualifying trap, or (None, 0)."""
    f = flag.normalized()
    width = f.weeks[1] - f.weeks[0] + 1
    candidates = []
    for t in traps:
        if f.chart not in t["charts"]:
            continue
        ov = _overlap(f.weeks, tuple(t["weeks"]))
        if ov and ov / width >= MIN_INSIDE_SHARE:
            candidates.append((accepts(t, f.issue), ov, t))
    if not candidates:
        return None, 0
    same_type, ov, trap = max(candidates, key=lambda c: (c[0], c[1]))
    return trap, ov


def score_flags(flags: list[Flag], traps: list[dict]) -> dict:
    """Score every flag and list the traps that were missed."""
    found: dict[str, str] = {}          # trap id -> best outcome so far
    scored = []
    for fl in flags:
        trap, _ = match_flag(fl, traps)
        if trap is None:
            outcome, trap_id = "false_alarm", None
        else:
            trap_id = trap["id"]
            outcome = "correct" if accepts(trap, fl.issue) else "partial"
            prev = found.get(trap_id)
            if prev == "correct" or (prev == "partial" and outcome == "partial"):
                outcome = "duplicate"
            else:
                found[trap_id] = outcome
        scored.append({"flag": fl, "outcome": outcome, "trap_id": trap_id,
                       "value": SCORE_VALUE[outcome]})
    # A later correct flag upgrades an earlier partial one; mark the earlier partial as duplicate.
    for tid, best in found.items():
        if best == "correct":
            for s in scored:
                if s["trap_id"] == tid and s["outcome"] == "partial":
                    s["outcome"], s["value"] = "duplicate", None
    missed = [t for t in traps if t["id"] not in found]
    detected = sum(1 for t in traps if found.get(t["id"]) == "correct")
    partial = sum(1 for t in traps if found.get(t["id"]) == "partial")
    false_alarms = sum(1 for s in scored if s["outcome"] == "false_alarm")
    # "Spotted" = located in the right chart and weeks, whether or not the pattern was named precisely.
    # Partial answers are credited as spotted, with the name as room for improvement (learner feedback).
    return {"scored": scored, "missed": missed, "n_traps": len(traps), "detected": detected,
            "partial": partial, "spotted": detected + partial, "false_alarms": false_alarms,
            "score": (detected + 0.5 * partial) / len(traps) if traps else 0.0}


def calibration(scored: list[dict]) -> dict | None:
    """Compare stated confidence with outcomes. Duplicates are excluded.

    gap  = mean |confidence - outcome value|   (0 is perfect calibration)
    bias = mean confidence - mean outcome      (> 0 means overconfident)
    """
    rows = [s for s in scored if s["value"] is not None]
    if not rows:
        return None
    conf = [s["flag"].confidence / 100 for s in rows]
    val = [s["value"] for s in rows]
    gap = sum(abs(c - v) for c, v in zip(conf, val)) / len(rows)
    bias = sum(conf) / len(conf) - sum(val) / len(val)
    overconfident = [s for s in rows if s["flag"].confidence >= 80 and s["value"] == 0.0]
    return {"gap": gap, "bias": bias, "n": len(rows), "overconfident_misses": len(overconfident)}


def calibration_label(cal: dict | None) -> str:
    """One-word summary that always agrees with calibration_message (same thresholds).

    The raw gap is not shown on its own: with confidence limited to 50-100% and outcomes of 0 or 1,
    even a well-calibrated learner has a large gap, which contradicted the message in live testing."""
    if cal is None:
        return "No flags"
    if cal["n"] < 2:
        return "Too few flags"
    if cal["bias"] > 0.15:
        return "Overconfident"
    if cal["bias"] < -0.15:
        return "Underconfident"
    return "Well matched"


def calibration_message(cal: dict | None) -> str:
    if cal is None:
        return "You did not submit any flags, so there is nothing to calibrate yet."
    if cal["overconfident_misses"]:
        k = cal["overconfident_misses"]
        lead = f"You were at least 80% sure on {k} flag{'s' if k > 1 else ''} that turned out to be false alarm{'s' if k > 1 else ''}. "
    else:
        lead = ""
    if cal["n"] < 2:
        return lead + ("With only one scored flag, there is not enough evidence to judge how well your "
                       "confidence matches your accuracy.")
    if cal["bias"] > 0.15:
        tail = "Overall your confidence ran well ahead of your accuracy. Before flagging, try to name the specific evidence on the chart."
    elif cal["bias"] < -0.15:
        tail = "You were more accurate than you expected. Trust your reading of the charts a little more."
    else:
        tail = "Your confidence was reasonably well matched to your accuracy."
    return lead + tail


# ---------------------------------------------------------------- Stage 3
def score_decision(choice: str, evidence_ids: list[str], decision_cfg: dict) -> dict:
    opt = decision_cfg["options"].get(choice)
    required = set(decision_cfg["required_evidence"])
    relevant = {e["id"] for e in decision_cfg["evidence"] if e["relevant"]}
    chosen = set(evidence_ids)
    return {
        "decision_score": opt["score"] if opt else 0.0,
        "decision_feedback": opt["feedback"] if opt else "No decision selected.",
        "required_cited": len(required & chosen),
        "required_total": len(required),
        "irrelevant_cited": sorted(chosen - relevant),
        "evidence_score": len(required & chosen) / len(required) if required else 1.0,
    }


def word_count(text: str) -> int:
    return len([w for w in (text or "").split() if any(ch.isalnum() for ch in w)])


# ---------------------------------------------------------------- Construction ("Define it")
def score_definition(choices: dict[str, str], define_cfg: dict) -> dict:
    """Score a learner-built metric part by part (numerator, denominator, time window).

    Gives practice in constructing a metric (the Apply outcome) instead of only recognizing one."""
    parts = []
    for key, part in define_cfg["parts"].items():
        chosen = choices.get(key)
        parts.append({"part": key, "label": part["label"], "chosen": chosen, "correct_option": part["correct"],
                      "correct": chosen == part["correct"],
                      "feedback": part["options"].get(chosen, "No option chosen.")})
    n = sum(p["correct"] for p in parts)
    return {"parts": parts, "n_correct": n, "n_total": len(parts), "score": n / len(parts) if parts else 0.0}


# ---------------------------------------------------------------- Retrieval practice
def score_retrieval(answers: list[int | None], questions: list[dict]) -> dict:
    results = [{"q": q["q"], "chosen": a, "correct": a == q["answer"], "why": q["why"],
                "answer_text": q["options"][q["answer"]]} for a, q in zip(answers, questions)]
    return {"results": results, "n_correct": sum(r["correct"] for r in results), "n_total": len(results)}


# ---------------------------------------------------------------- Guided vs independent detection
def split_guided(flag_result: dict, guided_trap_ids: list[str], traps: list[dict]) -> dict:
    """Separate issues found with the worked-example walkthrough from issues found independently.

    Flags on walkthrough traps show that guidance works, not that the learner can detect the issue,
    so they are reported separately and excluded from independent-detection evidence."""
    found = {s["trap_id"] for s in flag_result["scored"] if s["outcome"] in ("correct", "partial")}
    guided = set(guided_trap_ids)
    indep_traps = [t for t in traps if t["id"] not in guided]
    return {"guided_found": len(found & guided), "guided_total": len(guided),
            "independent_found": len(found - guided), "independent_total": len(indep_traps)}


# ---------------------------------------------------------------- Coverage confidence
def coverage_message(coverage_conf: int | None, detected: int, n_traps: int) -> str:
    """Confidence that *all* issues were found, compared with the share actually found.

    Flag-level confidence never sees issues the learner overlooked; this question does."""
    if coverage_conf is None or not n_traps:
        return ""
    found_share = detected / n_traps
    gap = coverage_conf / 100 - found_share
    base = f"You were {coverage_conf}% sure you had spotted everything; you spotted {detected} of {n_traps}."
    if detected == n_traps:
        return base + " Well judged." if coverage_conf >= 70 else base + " You found them all; trust your scan more."
    if gap > 0.25:
        return base + " Overlooked issues are the hardest to notice, so a quick final pass through the checklist pays off."
    return base + " Your sense of what you might have missed was reasonable."


# ---------------------------------------------------------------- Self-assessment calibration
def self_assessment_check(ratings: dict[str, int], decision_score: float, evidence_score: float) -> str | None:
    """Compare the learner's rubric self-rating with the parts the app scored automatically."""
    if not ratings:
        return None
    avg = sum(ratings.values()) / len(ratings)
    if avg >= 3.5 and (decision_score < 1 or evidence_score < 1):
        return ("You rated your rationale at the top of the rubric, but the decision or the cited evidence did not "
                "fully match the expert's. Look again at what the expert used that you did not.")
    if avg <= 2 and decision_score == 1 and evidence_score == 1:
        return ("Your decision and evidence matched the expert's, yet you rated yourself low. Your reasoning may be "
                "stronger than you think; check the rubric levels against your own words.")
    return "Your self-rating is consistent with the parts the app could score automatically."


def coverage_label(coverage_conf: int | None, detected: int, n_traps: int) -> str:
    """One-word summary of the single confidence question, using the same thresholds as coverage_message."""
    if coverage_conf is None or not n_traps:
        return "Not rated"
    if detected == n_traps:
        return "Well judged" if coverage_conf >= 70 else "Underconfident"
    return "Overconfident" if coverage_conf / 100 - detected / n_traps > 0.25 else "Well judged"


# ---------------------------------------------------------------- Confidence pattern across scenarios
def confidence_pattern(rows: list[dict], lesson_for_issue: dict[str, str]) -> dict:
    """Turn one confidence rating per scenario into a pattern by concept (peer feedback, Milestone 1:
    "if the learner is confident about certain concepts, identify that pattern and help close the gap").

    rows: one per finished scenario: {"scenario", "coverage", "found_issues", "missed_issues"}.
    Returns concepts missed while the learner was at least 80% sure they had found everything
    ("blind spots"), other missed concepts, and concepts shown, each with the primer lesson to review."""
    blind, missed, shown = {}, {}, {}
    for r in rows:
        sure = (r.get("coverage") or 0) >= 80
        for issue in r["missed_issues"]:
            (blind if sure else missed).setdefault(issue, []).append(r["scenario"])
        for issue in r["found_issues"]:
            shown.setdefault(issue, []).append(r["scenario"])
    missed = {k: v for k, v in missed.items() if k not in blind}
    as_list = lambda d: [{"issue": k, "scenarios": v, "lesson": lesson_for_issue.get(k)} for k, v in d.items()]
    return {"blind_spots": as_list(blind), "missed": as_list(missed), "shown": as_list(shown)}



# ---------------------------------------------------------------- Course assessments (Milestone 3)
def score_check(answers: dict, items: list[dict], not_sure: int | None = None) -> dict:
    """Score a pre- or post-check. answers maps item id -> chosen option index (or None / not-sure index).
    Unanswered and "not sure" count as incorrect. Also returns a score per learning outcome."""
    results, by_lo = [], {}
    for it in items:
        a = answers.get(it["id"])
        ok = a is not None and a != not_sure and a == it["answer"]
        results.append({"id": it["id"], "lo": it["lo"], "concept": it["concept"], "chosen": a, "correct": ok,
                        "not_sure": a == not_sure})
        c, t = by_lo.get(it["lo"], (0, 0))
        by_lo[it["lo"]] = (c + ok, t + 1)
    n = sum(r["correct"] for r in results)
    return {"n_correct": n, "n_total": len(items), "score": n / len(items) if items else 0.0,
            "by_lo": by_lo, "results": results, "n_not_sure": sum(r["not_sure"] for r in results)}


def misconceptions_held(results: list[dict], items: list[dict]) -> dict:
    """Map each wrong, non-"not sure" answer to the misconception its distractor reflects (items carry a
    "misconception" map from option index to misconception id). Returns {misconception id: [item ids]}."""
    by_id, held = {it["id"]: it for it in items}, {}
    for r in results:
        if r["correct"] or r.get("not_sure") or r["chosen"] is None:
            continue
        m = by_id[r["id"]].get("misconception", {}).get(str(r["chosen"]))
        if m:
            held.setdefault(m, []).append(r["id"])
    return held


def checklist_markdown(cfg: dict) -> str:
    """The downloadable launch review checklist (a job aid for real launch reviews)."""
    out = [f"# {cfg['title']}", "", cfg["intro"], ""]
    for sec in cfg["sections"]:
        out += [f"## {sec['heading']}", ""] + [f"- [ ] {i}" for i in sec["items"]] + [""]
    return "\n".join(out)


def estimate_message(estimate: int | None, actual: int, total: int) -> str:
    """One calibration question per check: how many do you think you got right?"""
    if estimate is None:
        return ""
    gap = estimate - actual
    if abs(gap) <= 1:
        return f"You estimated {estimate} of {total} and got {actual}: a well-judged estimate."
    if gap > 0:
        return (f"You estimated {estimate} of {total} and got {actual}. Confidence ran ahead of results; the "
                "missed questions below are worth a second look.")
    return f"You estimated {estimate} of {total} and got {actual}: you know more than you gave yourself credit for."


def score_transfer(plan: dict, charts: dict, decision: str | None, cfg: dict) -> dict:
    """Auto-scored parts of the transfer task: the measurement plan (LO2), chart patterns (LO3), and the
    decision (LO4). The written rationale is scored separately by a reviewer with the scenario rubric."""
    plan_res = [{"id": p["id"], "correct": plan.get(p["id"]) == p["answer"]} for p in cfg["plan"]]
    chart_res = [{"id": ch["id"], "correct": charts.get(ch["id"]) == ch["answer"]} for ch in cfg["charts"]]
    dec_ok = decision == cfg["decision_answer"]
    n = sum(r["correct"] for r in plan_res) + sum(r["correct"] for r in chart_res) + dec_ok
    total = len(plan_res) + len(chart_res) + 1
    return {"plan": plan_res, "charts": chart_res, "decision_correct": dec_ok, "n_correct": n, "n_total": total,
            "by_lo": {"LO2": (sum(r["correct"] for r in plan_res), len(plan_res)),
                      "LO3": (sum(r["correct"] for r in chart_res), len(chart_res)),
                      "LO4": (int(dec_ok), 1)}}
