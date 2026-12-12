"""Build the evaluation materials from the app's own content, so they can never drift from what learners see.

    python -m generator.make_docs

Writes:
  docs/Written_Guide.md (+ docs/guide_charts/*.png): the comparison condition. Same framework, products,
      lessons, scenarios, patterns, and expert reasoning as Metric Lab, as static text and charts, with no
      practice, interaction, or feedback. Only the format differs between the two arms.
  docs/Assessments.md: pre/post checks with answer keys, the transfer task and its rubric, and the
      evidence-centered design map from each observable action to a learning outcome.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from metric_lab import content as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
COLORS = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]


def raw(text: str) -> str:
    """Content is escaped for Streamlit markdown; undo that for plain markdown files."""
    return text.replace("\\$", "$") if isinstance(text, str) else text


def _fmt_axis(ax, yfmt: str) -> None:
    from matplotlib.ticker import FuncFormatter
    if yfmt.endswith("%"):
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1%}"))
    elif yfmt.startswith("$"):
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:,.0f}"))
    else:
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.1f}" if abs(v) < 100 else f"{v:,.0f}"))


def scenario_chart(sc: dict, chart: dict, trap: dict, path: Path) -> None:
    """Static chart of one planted pattern: every segment as its own line, the planted weeks shaded."""
    fig, ax = plt.subplots(figsize=(7, 3.2), dpi=150)
    if len(chart["series"]) > 1:
        # Several products on one chart: show one segment only, the one the explanation points to, so the
        # chart stays readable (all segments x all products was nine overlapping lines).
        named = [g for g in sc["segments"][1:] if g in trap["explanation"]]
        segs = [named[0] if named else sc["segments"][0]]
    else:
        segs = sc["segments"] if chart["kind"] == "rate" else [sc["segments"][0]]
    i = 0
    for seg in segs:
        frame = C.chart_frame(sc["id"], chart, seg)
        for s in chart["series"]:
            label = s["label"] if len(segs) == 1 else (seg if len(chart["series"]) == 1 else f"{seg}: {s['label']}")
            ax.plot(frame["week"], frame[s["label"]], marker="o", ms=3, lw=2 if seg == segs[0] else 1.4,
                    color=COLORS[i % 4], label=label)
            i += 1
    a, b = trap["weeks"]
    ax.axvspan(a - 0.5, b + 0.5, color="#E69F00", alpha=0.12, lw=0)
    ax.set_xlabel("Week since launch")
    ax.set_xticks(range(1, 13))
    _fmt_axis(ax, chart["yfmt"])
    ax.set_ylim(bottom=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="best")
    title = raw(chart["title"]) + (f" ({segs[0]})" if len(chart["series"]) > 1 else "")
    ax.set_title(title, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def lesson_chart(ch: dict, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6, 2.8), dpi=150)
    for i, s in enumerate(ch["series"]):
        if ch["kind"] == "bar":
            ax.bar([str(x) for x in ch["x_labels"]], s["values"], color=COLORS[i % 4], label=s["label"])
        else:
            xs = [x for x, v in zip(ch["x_labels"], s["values"]) if v is not None]
            vs = [v for v in s["values"] if v is not None]
            ax.plot(xs, vs, marker="o", ms=3, lw=2, color=COLORS[i % 4], label=s["label"])
    ax.set_ylabel(raw(ch["y_title"]), fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=0)
    if len(ch["series"]) > 1:
        ax.legend(fontsize=7, frameon=False)
    ax.set_title(raw(ch["title"]), fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def written_guide() -> str:
    common, primer = C.common(), C.primer()
    issues = common["issue_types"]
    out = ["# Measuring a Digital Feature: A Written Guide", "",
           "*Comparison condition for the Metric Lab evaluation. It covers the same framework, products, lessons, "
           "scenarios, patterns, and expert reasoning as Metric Lab, as text and static charts. Suggested time: "
           "about 45 minutes, the same as the three Metric Lab scenarios.*", "",
           "JT Morgan, JT FlexBuy, and all data are fictional.", "",
           "## 1. The setting", "",
           "You are an analyst at JT Morgan, a fictional bank that has launched JT FlexBuy, a buy now, pay later "
           "feature in its mobile app. Leadership wants to know whether the launch is working.", "",
           "| Product | Purchase size | Structure | Cost to customer |", "|---|---|---|---|",
           "| JT FlexBuy | $50 to $499.99 | 4 monthly installments | 0% interest, no fee |",
           "| JT FlexBuy Plus | $500 and above | 4 monthly installments | 0% interest, 4.5% fee |",
           "| JT FlexBuy Plan | $500 and above | 6, 12, or 24 monthly installments | Fixed interest rate "
           "(illustrative 15.99% APR) |", "",
           "## 2. The framework", "",
           "Measure a feature in three stages, each feeding the next: **adoption** (are eligible customers trying "
           "it?), **engagement** (do they come back?), and **value** (does it create real value, net of losses?).", "",
           "Within each stage, metrics play one of three roles. **Success metrics** tell you whether the feature "
           "is working. **Guardrails** must not get worse while you chase success. **Vanity metrics** look "
           "impressive but do not support a decision.", "",
           "Every rate has a numerator (what you count), a denominator (who could have done it), and a time "
           "window. Choose all three deliberately.", "",
           "## 3. Seven patterns to know", ""]
    (DOCS / "guide_charts").mkdir(parents=True, exist_ok=True)
    for les in primer["lessons"]:
        out += [f"### {raw(les['title'])}", "", f"**In one sentence:** {raw(les['one_line'])}", "",
                f"**Everyday example:** {raw(les['analogy'])}", "", f"**At JT FlexBuy:** {raw(les['bnpl'])}", ""]
        if ch := les.get("chart"):
            name = f"guide_charts/lesson_{les['id']}.png"
            lesson_chart(ch, DOCS / name)
            out += [f"![{raw(ch['title'])}]({name})", "", f"*{raw(ch['caption'])}*", ""]
        out += [f"**What to look for:** {raw(les['look_for'])}", ""]
    out += ["## 4. The launch review, scenario by scenario", "",
            "Each scenario below shows the memo leadership sent, the charts that matter, what they reveal, and "
            "how an expert would decide.", ""]
    for sc in C.scenarios():
        traps = C.traps(sc["id"])
        charts = {c["id"]: c for c in sc["charts"]}
        b = sc["briefing"]
        out += [f"### {raw(sc['title'])}", "", f"> **From:** {raw(b['from'])}  ", f"> **Subject:** {raw(b['subject'])}", ">"]
        body = b["body"] if isinstance(b["body"], list) else str(b["body"]).split("\n")
        for para in body:
            out += [f"> {raw(para)}", ">"]
        out += ["", f"**In plain words:** {raw(sc['plain_summary'])}", "",
                "**Metrics and their roles:**", ""]
        roles = common["role_nouns"]
        for m in sc["metrics"]:
            if m["name"] in sc["sort_metrics"]:
                out.append(f"- *{raw(m['name'])}*: a {roles[m['role']]}. {raw(m['feedback'])}")
        out += ["", "**What the dashboard shows:**", ""]
        for t in traps:
            ch = charts[t["charts"][0]]
            name = f"guide_charts/{sc['id']}_{t['id']}.png"
            scenario_chart(sc, ch, t, DOCS / name)
            out += [f"**{raw(t['title'])}** ({issues[t['issue']]}, weeks {t['weeks'][0]} to {t['weeks'][1]})", "",
                    f"![{raw(ch['title'])}]({name})", "", raw(t["explanation"]), ""]
        out += ["Not every chart shows a problem: part of the job is knowing when not to raise an alarm.", "",
                f"**How an expert would decide:** {raw(sc['decision']['expert_rationale'])}", ""]
    out += ["## 5. Checks to run on any dashboard", ""]
    out += [f"- {raw(item)}" for item in common["process_checklist"]]
    out += ["", raw(common["mindset_note"]), ""]
    return "\n".join(out)


def assessments() -> str:
    course, common = C.course(), C.common()
    issues = {**common["issue_types"], "none": "Nothing misleading here"}
    out = ["# Metric Lab: Assessments", "",
           "All assessments live inside the app (sidebar steps 1, 4, 5, and 6, and in every scenario). This document "
           "lists them with answer keys for reviewers and raters.", "", "## Learning outcomes", ""]
    out += [f"- **{k}.** {raw(v)}" for k, v in course["outcomes"].items()]
    out += ["", "## Pre-test and post-test (parallel forms)", "",
            "In the app these are the *Baseline check* (pre-test) and the *Progress check* (post-test). "
            "Twelve selected-response items each. Item *n* of the two forms targets the same outcome and concept "
            "in a different context. Every item adds \"I'm not sure\" as the last option (scored as incorrect) to "
            "reduce guessing noise. Options appear in a fixed order in which the correct answer's position is "
            "balanced across items. Each form ends with one calibration question: \"How many of these 12 do you "
            "think you got right?\" The order of the forms is counterbalanced: each session is randomly assigned "
            "Form A before and Form B after, or the reverse (a study link can fix the order with `?order=AB` or "
            "`?order=BA`), and the order is logged. After the pre-test, learners see their score next to their "
            "estimate and a suggested starting point. Answer explanations are optional: learners are told the "
            "trade-off and choose whether to see them (`baseline_feedback_viewed` is logged, so the evaluation can "
            "account for it). The post-test's item-by-item explanations stay hidden until the transfer task is "
            "submitted, because they cover the ideas it scores.", "",
            "| # | Outcome | Concept | Form A | Form B |", "|--|----|--------|----------------|----------------|"]
    for a, b in zip(course["forms"]["pre"], course["forms"]["post"]):
        out.append(f"| {a['id'][1:]} | {a['lo']} | {a['concept']} | {raw(a['q'])} **Key:** "
                   f"{raw(a['options'][a['answer']])} | {raw(b['q'])} **Key:** {raw(b['options'][b['answer']])} |")
    mis = course["misconceptions"]
    out += ["", "### Misconception map", "",
            "Every distractor is tagged with the misconception it reflects, so a wrong answer is evidence of a "
            "specific belief, not only of a missed item. After the transfer task, *My results* lists the "
            "misconceptions behind a learner's wrong answers before and after (\"I'm not sure\" is not counted).",
            "", "| Misconception | What it means | Distractors (item: Form A / Form B) |", "|------|----------|------|"]
    for mid, m in mis.items():
        where = []
        for a, b in zip(course["forms"]["pre"], course["forms"]["post"]):
            na = sum(v == mid for v in a["misconception"].values())
            nb = sum(v == mid for v in b["misconception"].values())
            if na or nb:
                where.append(f"{a['id'][1:]}: {na}/{nb}")
        out.append(f"| {raw(m['label'])} | {raw(m['explain'])} | {', '.join(where)} |")
    tr = course["transfer"]
    out += ["", f"## Transfer task: {raw(tr['title'])}", "", raw(tr["memo"]), "",
            "**Part A, measurement plan (LO2).** Selected response, auto-scored:", ""]
    for p in tr["plan"]:
        out.append(f"- {raw(p['label'])}. **Key:** {raw(p['options'][p['answer']])}. {raw(p['why'])}")
    out += ["", f"**Part B, review the first eight weeks (LO3).** {raw(tr['review_intro'])}", ""]
    for ch in tr["charts"]:
        out.append(f"- {raw(ch['title'])}. **Key:** {issues[ch['answer']]}. {raw(ch['why'])}")
    out += ["", f"**Part C, decision (LO4).** {raw(tr['decision_q'])} **Key:** {common['decisions'][tr['decision_answer']]}. "
            f"{raw(tr['decision_why'])}", "",
            "**Written rationale (LO4), rated by reviewers.** Two raters blind to condition score each rationale "
            "with the analytic rubric below (the same rubric learners apply to themselves in every scenario). "
            "Agreement is reported as Cohen's weighted kappa.", "",
            "| Criterion | 1 | 2 | 3 | 4 |", "|---|---|---|---|---|"]
    for crit in common["rubric"]:
        out.append(f"| {raw(crit['criterion'])} | " + " | ".join(raw(l) for l in crit["levels"]) + " |")
    out += ["", raw(common["rubric_note"]), "", "## Reflection and survey", ""]
    for q in course["reflect"]:
        extra = f" ({', '.join(raw(o) for o in q['options'])})" if q["type"] == "choice" else (
            " (1 to 5)" if q["type"] == "scale" else " (free text)")
        out.append(f"- {raw(q['q'])}{extra}")
    out += ["", "## Evidence-centered design map", "",
            "Each observable action is mapped in advance to the outcome it is evidence for (Shute, 2011). All are "
            "recorded in the downloadable activity log.", "",
            "| Observable action | Where | Logged as | Outcome | Evidence of |", "|---|---|---|---|---|",
            "| Sort six metrics into success, guardrail, vanity | Each scenario, step 2 | `sort_checked` | LO1 | Classifying a metric's role |",
            "| Build a metric from numerator, denominator, window, and name a guardrail | Each scenario, step 2 | `definition_checked` | LO2 | Constructing a measure |",
            "| Mark weeks on a chart and choose the explaining pattern | Each scenario, step 3 | `flag_added`, `flag_scored` | LO3 | Detecting and naming misleading patterns (spotted vs. named precisely) |",
            "| Observations on charts with nothing wrong | Each scenario, step 3 | `flag_scored` (not supported) | LO3 | Discrimination: knowing when not to raise an alarm |",
            "| Hint requests and their timing | Scenarios 1 to 3 | `hint_used` | LO3 (process) | Help-seeking |",
            "| \"How sure are you that you spotted everything?\" | Each scenario, before submitting | `flags_submitted` (coverage) | Metacognition | Calibration of coverage |",
            "| Recommendation, cited evidence, rationale | Each scenario, step 4 | `decision_submitted` | LO4 | Evaluating trade-offs |",
            "| Self-rating of the rationale | Each scenario, step 4 | `self_assessment` | Metacognition | Calibration of self-assessment |",
            "| Pre- and post-test, with estimate | Steps 1 and 4 | `check_submitted` | LO1 to LO4 | Learning gain; calibration |",
            "| Choosing to see pre-test explanations | Step 1 | `baseline_feedback_viewed` | Process | Help-seeking; a covariate for the gain |",
            "| Distractor chosen on the pre- or post-test | Steps 1 and 4 | `check_submitted` (misconceptions) | LO1 to LO4 | Which misconceptions a learner holds, before and after |",
            "| Transfer task | Step 5 | `transfer_submitted` | LO2, LO3, LO4 | Transfer to a new feature |",
            "| Reflection and survey | Step 6 | `reflection_submitted` | Experience | Perceived ease, usefulness, difficulty; misconception held |",
            ""]
    return "\n".join(out)


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    (DOCS / "Written_Guide.md").write_text(written_guide())
    (DOCS / "Assessments.md").write_text(assessments())
    print("wrote", DOCS / "Written_Guide.md", "and", DOCS / "Assessments.md")


if __name__ == "__main__":
    main()
