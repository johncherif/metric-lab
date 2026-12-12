# Metric Lab: BNPL Launch Review

A scenario-based simulator and self-paced course for CS6460 (Educational Technology). Learners play an analyst at
**JT Morgan**, a fictional bank, reviewing the launch of **JT FlexBuy**, a buy now, pay later feature, and practice
measuring a digital feature across **adoption, engagement, and value**. The bank, its products, and all data are
fictional.

Live app: https://metric-lab-ak4y7yphinrdtg6fdcethz.streamlit.app

Each scenario has four steps:

1. **Briefing:** a memo, the learning objectives, and a committed first impression.
2. **Choose and define metrics:** sort six candidate metrics into success, guardrail, or vanity, then build one metric
   from its numerator, denominator, and time window.
3. **Read the dashboard:** record observations (mark the weeks where something looks off and choose the pattern that
   explains it); the review separates issues spotted from issues named precisely.
4. **Decide and justify:** recommend ship, iterate, or roll back, cite evidence, compare the rationale with an
   expert's, and rate it on a four-level rubric.

Support fades: Scenario 1 is a worked example, Scenario 2 offers hints on request, and Scenario 3 has no walkthrough
and two counted hints.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
streamlit run streamlit_app.py
```

## Tests

```bash
python -m pytest -q
```

The suite covers the scoring rules and their edge cases, confirms that the generator really plants each trap its
answer key describes, checks that every content file is internally consistent, and plays every scenario end to end
with Streamlit's `AppTest` harness.

## Change the data or content

* **Data and answer keys:** edit `generator/generate.py`, then run `python -m generator.generate`. Each scenario's data
  (`data/scenarioN_data.csv`) and answer key (`data/scenarioN_key.json`) are written together from one seeded function,
  so they cannot drift apart.
* **Scenario text, metrics, charts, decisions:** edit `content/scenarioN.json`. Shared labels and the rubric are in
  `content/common.json`. Run the tests afterwards; they catch broken references between content and answer keys.

## The course path and the evaluation arms

The app contains the whole learning experience, in sidebar order: Baseline check (pre-test), Learn the basics,
Scenarios 1 to 3, Progress check (post-test), Apply it (transfer task: Instant Credit Line Increase), Reflect, and My
results. Content lives in `content/course.json`.

For the evaluation, the same app serves two arms:

- **Metric Lab arm:** the normal link.
- **Written guide arm:** the link with `?arm=guide` appended. The primer and scenarios are replaced by
  *Read the guide* (`docs/Written_Guide.md`); everything else is identical. The activity log records the arm.

Other link options: `?order=AB` or `?order=BA` fixes which quick-check form comes first (otherwise random and
logged), and `?notes=1` turns on **design notes**, short notes for reviewers naming the course principle behind
each feature (also a toggle in the sidebar; off by default).

`docs/Written_Guide.md` and `docs/Assessments.md` are generated from the content files, so they always match
the app. The Launch Review Checklist PDF (`docs/Launch_Review_Checklist.pdf`) is built from `content/course.json` with
`python -m generator.make_checklist` (needs `reportlab`, in `requirements-dev.txt`). Regenerate the docs after
changing content:

```bash
python -m generator.make_docs
```

The evaluation plan is in `docs/Evaluation.md`.

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repository (public, or private with Streamlit's GitHub access granted).
2. Sign in at Streamlit Community Cloud with GitHub and create a new app from the repository.
3. Set the main file to `streamlit_app.py` and choose a Python version that matches your local one (built on 3.13).
4. Open the app link in an incognito window to confirm it loads without signing in.

The free tier puts apps to sleep after a period without traffic. The first visit after that takes about a minute to
wake the app; reviewers should be warned in the Instructions document.

## Project layout

```
streamlit_app.py        Streamlit UI: navigation and the three stages
metric_lab/scoring.py   Pure scoring functions (metric sorting, flags, calibration, decision)
metric_lab/charts.py    Plotly figures and chart-selection handling
metric_lab/content.py   Loads content, data, and answer keys; computes chart series
metric_lab/logger.py    In-session event log and CSV export
generator/generate.py   Seeded synthetic data and answer keys for all scenarios
content/                Scenario content (JSON) and shared labels/rubric
data/                   Generated data and answer keys (committed so the app needs no build step)
tests/                  Unit, generator, content-integrity, and end-to-end tests
DEVLOG.md               Design decisions and edge cases found while building
```

## Privacy

No login and no personal data. Learner actions are kept only in the browser session and can be downloaded as a CSV
by the learner. Closing or refreshing the tab clears progress.
