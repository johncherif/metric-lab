# Development log: design decisions and edge cases

Notes kept while building, for the milestone videos and the final report. Each entry says what happened, what changed,
and which course concept (if any) the change relates to.

## Data and content

| Finding | Change | Why it matters |
|---|---|---|
| Splitting "customers shown the offer" across the three products made no sense: the offer is not product-specific. | One row per week and segment; products are separate count columns (`plans_flex4`, ...). | Rates by product would otherwise use a meaningless denominator. |
| Averaging segment rates would give the wrong "All customers" rate. | Data stores **counts only**; every rate is recomputed from summed numerators and denominators. | Correctly weighted blends are essential for the Simpson's paradox scenario to be honest. |
| In Scenario 3, total card interest rose with the growing customer base and hid the cannibalization. | Show interest **per Flex Plan customer**. | The same denominator lesson the simulator teaches applied to building it. |
| Default rates for weeks 1 to 4 would show as 0%, but no first payments were due yet. | Rates with a zero denominator are blank, not zero; the chart note explains that payments start in week 5. | A 0% that means "no data" is itself a misleading metric. |
| A flat 0% charge-off line auto-scaled to an odd axis. | Charge-off and default charts share a fixed 0 to 7% scale. | Lets learners see "zero" next to a rising default rate on the same scale. |
| Content was authored grouped by role (all success metrics first). | Metrics and evidence are shown in a stable shuffled order. | Prevents learners from inferring answers from position (a validity threat to the assessment). |

## Scoring rules

| Edge case | Rule |
|---|---|
| One flag stretched across weeks 1 to 12 would "find" every trap on a chart. | At least half of a flag's weeks must fall inside the trap. |
| Several flags on the same issue. | Each issue is credited once; extra flags are shown as duplicates and are not counted as false alarms. |
| A later flag diagnoses an already-found issue differently. | Shown as a duplicate with the correct diagnosis, so the conflicting reasoning is visible. |
| A wrong diagnosis followed by a correct one on the same issue. | The correct flag wins; the earlier one becomes a duplicate. |
| A week range entered backwards (12 to 5). | Normalized before scoring. |
| One issue is visible on more than one chart (for example, the base change shows on the rate, impressions, and plan-count charts). | Traps list every chart where they can legitimately be seen. |
| Calibration with no flags, or only one. | No flags: "nothing to calibrate." One flag: the app declines to judge calibration from a single data point. |
| Learner submits with no flags. | Allowed, but only after confirming they found nothing worth flagging. |
| Stage 1 feedback reveals the correct answers. | Only the first attempt is scored; answers lock after checking. |
| Decision rationale left blank or one line. | Minimum 25 words, a recommendation, and at least one cited observation before submitting. |

## Interface (found in browser testing)

| Finding | Change |
|---|---|
| A range slider initialized only from session state collapsed to a single week. | Replaced with "From week" and "To week" selectors, which are also more keyboard-friendly. |
| A drag that started just past a marker (x = 5.1) dropped that week when only selected points were used. | Box edges round to the nearest week; selected points are the fallback. |
| The box selection stayed on the chart after a flag was added. | Charts are re-keyed after each flag, which clears the selection. |
| The locked rationale text box came back empty after submission. | The learner's rationale is shown as plain text beside the expert's. |

## Deployment (found on Streamlit Community Cloud)

| Finding | Change |
|---|---|
| Dollar amounts such as "$50 to $499.99" rendered as a math formula, because Streamlit markdown treats text between two "$" signs as LaTeX. Affected the products table, the Scenario 2 threshold explanation, and the Scenario 3 expert rationale. | All display text is escaped when content loads (Plotly legend labels are left raw, since Plotly is not markdown). A test now fails if an unescaped "$" reaches the interface. |
| The hidden `.streamlit/config.toml` was not uploaded, so the app ran in the viewer's dark theme with default red buttons; the hard-coded white chart background then clashed with the dark page. | Charts no longer hard-code colors and follow the Streamlit theme in light or dark mode. Config file still recommended for the intended look. |
| In a narrow window, Plotly chart titles were cut off and the legend overlapped the title. | Chart titles are rendered by Streamlit above each chart so they wrap; the legend sits just above the plot area. |
| The "Analyst: look here" label was nearly invisible on the light shading. | Label drawn in a darker amber that reads in both themes. |

## Live test of all three scenarios (Oct 31)

| Finding | Change |
|---|---|
| Escaping "$" for markdown also escaped Plotly number formats ("$,.0f"), so Scenario 3's dollar axes showed raw numbers. | Machine-read keys (number formats, ids, column names) are never escaped; a test compares formats with the source files. |
| Feedback read "This is a vanity or misleading." | Feedback uses short role nouns ("a vanity metric", "a guardrail"). |
| The review said confidence was "well matched" while the summary showed a 40% confidence gap. With confidence limited to 50-100% and outcomes of 0 or 1, the raw gap is large even for a calibrated learner. | Summary and results show one label computed with the same thresholds as the message. |
| The first hint pointed at an issue already found. | Hints target issues not yet found (support where it is needed). |
| Learners had to find the next scenario in the sidebar. | "Go to Scenario N" button on the summary. |
| A learner flagged every Scenario 2 issue, then chose "Ship" against those findings; another rated their own rationale 16/16 after a partly correct decision. | Open design items: show the learner's flags on the decision screen; compare self-ratings with auto-scored parts. |

## Iteration after the Milestone 1 critique (Nov 1)

Aligned with the submitted proposal: the fictional bank is **JT Morgan** and the product family is **JT FlexBuy**
(FlexBuy, FlexBuy Plus with a 4.5% fee, FlexBuy Plan with a fixed interest rate). The start page frames adoption,
engagement, and value as a flywheel and states the growth-mindset premise of the proposal.

| Critique or source | Change | Course concept |
|---|---|---|
| The Apply outcome was never practiced: learners only sorted ready-made metrics | "Define it" step: build a metric from numerator, denominator, and time window, with feedback on each part, and name a guardrail | Constructive alignment (Biggs) |
| Scenario 1 walkthrough answers counted as detections | Flags on walkthrough issues are tagged "guided" and reported separately from issues found independently | Measurement validity |
| "Something is always wrong" cue | Scenario 1 adds a clean complaints chart with nothing planted; every briefing says some charts are fine | Validity; desirable difficulty |
| Confidence slider defaulted to 70%, and overlooked issues never counted | Confidence is an active choice for every flag (no default); a required "did you find every issue?" rating is compared with issues found | Metacognition: calibration |
| Self-rating 16/16 after a partly correct decision went unremarked | Summary compares the rubric self-rating with the auto-scored decision and evidence | Calibration of self-assessment |
| A learner flagged every issue, then decided against those findings | Decision screen opens with "What the dashboard showed" | Constructive alignment; Sadler |
| Feedback was mostly task-level | Review adds a process checklist and a growth-mindset note | Hattie & Timperley (process level); attribution theory |
| Add-these: productive failure | Each scenario opens with a committed first impression; the summary contrasts it with the expert view | Productive failure (Kapur) |
| Add-these: help-seeking | Hints unlock after a first flag or two minutes; hint timing is logged | Help-seeking research |
| Add-these: SOLO rubric (also Varun's peer review) | Rubric levels explained as SOLO levels; one example rationale per level for each scenario | SOLO taxonomy; Sadler (exemplars) |
| Add-these: expectancy-value | "Why this matters" in every briefing; early success via the worked example | Expectancy-value theory |
| Gagné's events | Learning objectives at the top of each briefing; a recall check opens Scenarios 2 and 3 (interleaving Scenario 1 and 2 content) | Gagné; testing effect; interleaving |
| Accessibility | Text description for each chart and a "View as a table" option; glossary in the sidebar and start page | UDL; Mayer's pre-training principle |
| Yanze's peer review: time on task | Time in every stage is logged and summarized | Controlled experiments: threats to validity |
| Akilan's peer review: real tools | "Download this scenario's data (CSV)" for exploring in Excel, Tableau, or Power BI | Authenticity, without added cognitive load |
| Tester feedback (two non-analyst testers): interesting but difficult | Glossary, objectives, and process checklist reduce the vocabulary barrier; testers sit outside the target audience of analysts and PMs | Rosenshine (~80% success in guided practice); audience fit |

## Iteration after Milestone 1 peer feedback (Nov 10)

| Feedback (source) | Change | Course concept |
|---|---|---|
| Confidence asked too often (John; Shivani: "keep it, but use it") | Per-flag confidence removed. One question per scenario ("how sure are you that you found every issue?"). "My results" turns those ratings into a pattern by concept: issues missed while 80% or more sure are listed as blind spots, each linked to the lesson that teaches it | Calibration and metacognitive monitoring; feedback that closes the gap (Sadler) |
| Hard for outsiders; "ELI5 some sections" (Livia); "a curriculum that walks through the concepts" (Shivani); both testers | New "Learn the basics" primer: seven plain-language lessons, each with a one-sentence idea, an everyday analogy, the JT FlexBuy example, a small chart, and a quick check. Every issue type maps to a lesson, and missed issues link back to it | Mayer's pre-training principle; worked examples; UDL (multiple means of representation) |
| Each briefing memo assumes analytics vocabulary | "In plain words" summary at the top of every briefing | Coherence and signaling (Mayer); UDL |
| Scenario 1 felt long; cut the sort to about six (Xuanzhe) | Six metrics per scenario instead of twelve, all three roles represented, mixed counts per role so elimination does not give answers away | Cognitive load (extraneous load) |
| "Need a hint?" before submitting (Xuanzhe); do not hold hints back, frame the delay as productive failure (grader) | Hint button available from the start; a short note invites a first look on your own. Time and flags before each hint are still logged | Productive failure (Kapur); help-seeking |
| Assessment felt like a language-test writing task (Livia) | Plain-language meaning of ship, iterate, and roll back; "Fill in sentence starters" button; minimum length lowered from 25 to 15 words; bracketed starters must be replaced before submitting | Scaffolding; UDL (multiple means of expression) |
| Keep the self-assessment but make it one quick rating after the comparison (Xuanzhe) | One holistic rating (four plain SOLO levels) right below the side-by-side comparison, replacing four criteria. The check against the auto-scored parts is unchanged | SOLO taxonomy; calibration of self-assessment |
| Get at least one analyst or PM before the next milestone (grader) | Open: recruit analyst and PM testers for the next round | Audience fit |

Found while testing this iteration: the primer's progress bar was drawn before a quick check was recorded, so it read "0 of 7" after a correct answer. It is now drawn after the lessons.


Found in live testing (Nov 10, deployed Milestone 1 build):

| Finding | Change |
|---|---|
| A flag left on the form's defaults (first chart, weeks 1 to 12, no drag) was scored Correct for the weeks 5 to 12 base-change trap, because 8 of its 12 weeks fell inside the trap and the rule required only half. A learner could earn credit without locating anything. | Week selectors start empty and reset after each flag, so the learner must mark weeks by dragging or choosing. A flag now needs at least 75% of its weeks inside the trap; a slightly wide drag (weeks 4 to 12) still counts. |
| On "My results", an issue found through the Scenario 1 walkthrough was listed under "ideas you have shown you can spot" | Walkthrough finds are excluded from that list, consistent with the guided/independent split in the review |
| The deployed app still showed the Milestone 1 build and the dark theme | Redeploy, and add `.streamlit/config.toml` on GitHub |

## Design pass after live testing (Nov 14)

| Finding (live test, Nov 14) | Change | Principle |
|---|---|---|
| Dragging on a chart filled the flag form about 1,100 px further down, off-screen, so nothing showed the drag had worked | The flag panel sits beside the charts and stays in view while scrolling (stacks below on narrow screens); a toast confirms each selection; the panel shows "No weeks selected yet" until weeks are marked | Visibility of system status (Nielsen); spatial contiguity (Mayer) |
| The dashboard step held the walkthrough, five charts, the form, hints, the coverage question, and the full review on one long page | After submitting, the review opens in its own tab, with the charts and answer shading in a second tab | Segmenting (Mayer) |
| Two charts side by side were cramped at laptop widths | Charts are stacked in one column while flagging | Legibility |
| Large red boxes for every miss read as a failing grade beside the growth-mindset note | Incorrect answers, misses, and false alarms use amber instead of red throughout | Attribution theory; growth mindset |
| `config.toml` sat at the repository root, so the light theme never applied | Moved to `.streamlit/config.toml` | |
| The repository held duplicate copies of most files at the root and an old `metric-lab 3` folder | Clean upload package; duplicates listed for deletion | Maintainability |


Found in live testing after the Nov 15 upload:

| Finding | Change |
|---|---|
| Starting a second drag inside the first selection box moved that box instead of drawing a new one, so the weeks came out as 12 to 12 | The box clears after each selection, and the marked weeks are drawn on the chart as "Your selection" shading, which also updates when weeks are picked by hand |
| With the sidebar open on a laptop-width window, the side panel shrank to about 130 px and the dropdowns were cut off ("Custome...") | The panel's width is based on the main area, not the window: below 700 px it moves under the charts (the confirmation message and shading still show the selection); above that it is wider (ratio 1.6 to 1) |
| `config.toml` was uploaded to the repository root again | GitHub's upload button cannot create the hidden `.streamlit` folder; it must be made with "Create new file" |

Still open: the issue-type menu shows learners the seven issue types, which cues what to look for. Kept as a deliberate scaffold; to be discussed in the report as a limit on how well the dashboard step measures unaided detection.

## Accessibility and difficulty pass (Nov 15)

Feedback from the author's own run of Scenario 3, two coworkers, and earlier testers: the experience is intuitive and
informative, but difficult and long for people without analytics background.

| Feedback | Change | Principle |
|---|---|---|
| Scenario 3 scored "0 of 2" when both problems were located in the right chart and weeks, only named differently | Review shows "Issues spotted" (right chart and weeks) separately from "Named precisely". A located but differently named answer is shown in blue as "Spotted", with the better name as room to improve and a link to its lesson. Coverage confidence, the results table, and the blind-spot list use the spotted count | Feedback that credits progress (Hattie & Timperley); growth mindset |
| The first-payment default rate is itself a guardrail (the sorting step calls it one), yet "a guardrail is getting worse" was marked wrong there | Traps can list accepted alternatives; on that chart "guardrail" counts as correct, with a note that "lagging indicator" is the sharper name | Construct validity: do not penalize a defensible reading |
| "Flags" framed patterns such as Simpson's paradox and the novelty effect as errors to catch, which they are not | Learner-facing language changed to recording observations and choosing the pattern that explains them ("Record an observation", "Which pattern explains it?", "Not supported by the data") | Authentic task framing |
| Product terms were only on the start page | "The three JT FlexBuy products" reference in the sidebar, at the top of every dashboard, and on the decision screen | Reduce memory load (cognitive load theory) |
| Pattern names were jargon at the moment of choosing | "What do these patterns mean?" beside the pattern menu, with the primer's one-sentence explanation for each | Pre-training and just-in-time support (Mayer) |
| The dashboard checklist appeared only after submitting | "Checks to run before you submit" in the observation panel, plus "How to read these charts" at the top of each dashboard | Job aids for novices; scaffolding |
| Scenario 3 left novices with no help at all | Two counted hints on request; still no walkthrough or highlights, so support still fades | Scaffolding and fading; expertise reversal |
| After the Nov 15 deploy, the live app kept serving the old Scenario 3 content (no hint button) because content files were cached in memory and the caching module itself had not changed | Content caches are keyed on file modification times, so changed JSON or data files are reloaded without an app restart | Deployment reliability |

A switch away from Python and Streamlit (for example, to a JavaScript front end for direct chart annotation) was
considered and set aside for this term because of the timeline and scope; it is noted as future work.

## Milestone 3: the complete experience and the evaluation (Nov 26)

The proposal planned a Google Sites course around the app. The final-project instructions allow an independent
learning app to embed the experience itself, as long as it is clear how the app is used, so the whole path now lives
inside Metric Lab: one link for reviewers, no switching between a site and the app (split attention), and every step
in the same activity log.

| Addition | Detail | Course concept |
|---|---|---|
| Course path on the start page and in the sidebar | Six steps with time estimates and "Open" buttons; a progress list in the sidebar | Advance organizer; Gagné (inform learners of the objective); segmenting |
| Quick check before and after | 12 items each, parallel forms (item n targets the same outcome and concept in a new context); "I'm not sure" option; one estimate question per form; before-check reveals nothing, after-check shows before/after and item feedback | Backward design; diagnostic and summative assessment; calibration; testing effect |
| Transfer task: Instant Credit Line Increase | The feature named in the proposal. Part A builds the measurement plan (LO2), Part B reads three static charts from its first eight weeks (LO3, one with nothing wrong), Part C decides and writes a rationale (LO4) scored by blind raters with the scenario rubric | Transfer; constructive alignment (Biggs); Sadler |
| Reflection | Misconception held at the start, first habit, ease, usefulness, difficulty | Metacognition; evaluation survey |
| Results | Before / after / transfer by learning outcome | Feedback on progress (Hattie & Timperley) |
| Written-guide arm (`?arm=guide`) | The comparison condition, generated from the same content files with static charts, so content cannot drift between arms; arm and reading time are logged | Controlled comparison; content-matched control |
| `docs/Evaluation.md`, `docs/Assessments.md` | Evaluation plan draft (ANCOVA, Hedges' g, power table, time on task, ethics) and assessments with answer keys, rubric, and the evidence-centered design map | Evidence-centered design (Shute); Belmont principles |
| Data notice before the first check | Voluntary, anonymous, log stays in the browser until downloaded | Ethics in researching learners |

Found while building:

| Finding | Change |
|---|---|
| Most correct answers in the first draft of the checks sat in the second position, a cue a test-wise learner could use | Options are shown in a fixed order that places the correct answer first, second, or third four times each per form; "I'm not sure" stays last. A test checks the balance |
| The generated guide's default-rate chart drew nine overlapping lines (three segments by three products) | Charts with several products show one segment: the one the explanation refers to |
| The evidence map first cited event names the app does not log | Corrected to the logged names (`sort_checked`, `definition_checked`, `hint_used`) |

## Assessment validity pass after peer review (Dec 8)

Reviewing a classmate's proposal (ChartCheck, on misleading chart encodings) surfaced two weaknesses in my own assessment design.

| Finding | Change | Principle |
|---|---|---|
| The after-check showed item-by-item explanations *before* the transfer task, and they explain the same ideas the transfer task scores, so they could inflate transfer scores in both arms. | Explanations stay hidden until the transfer task is submitted; the after-check shows scores and a note, and *My results* links back to the explanations afterward. | Assessment validity: feedback from one measure must not cue the next. |
| Form A was always the before-check and Form B always the after-check, so any difference in form difficulty would look like learning. | Form order is counterbalanced: each session is randomly assigned AB or BA (fixable with `?order=AB` or `?order=BA`), and the order and form version are logged. | Counterbalancing in within-subject designs. |

Also added to the evaluation plan: false alarms (sound charts marked as misleading in the transfer task) as a secondary measure, since practice could raise detection simply by making learners suspicious of every chart, and a check for form-order effects. Two tests cover the new behavior (75 in total).

## Ideas from classmates' proposals (Dec 8)

Reading five more peer proposals suggested three additions.

| Source idea | Change | Principle |
|---|---|---|
| Misconception-based distractors with targeted feedback (Frontier, introductory microeconomics) | Every quick-check distractor is tagged with the misconception it reflects (nine in all, including the three from the proposal). After the transfer task, *My results* lists the misconceptions behind wrong answers before and after, with a short explanation of each that remains. Counts are logged with each check. | Conceptual change: name the belief, not only the miss (Posner et al., 1982); evidence-centered design. |
| A downloadable protocol checklist at the end (InfantGuard, infant triage) | *Launch review checklist* download on the Reflect and *My results* pages: measurement plan, dashboard checks and review habits. Both arms receive it. | Transfer to the workplace: a job aid for the real task. |
| Validated instruments instead of homemade survey items (Frontier's IMI; InfantGuard's SUS) | The evaluation's exit survey uses the System Usability Scale and two Intrinsic Motivation Inventory subscales (value/usefulness, perceived competence). The app's short reflection is unchanged, to keep it short. | Measurement validity. |

Recorded as future work: showing weeks 13 to 26 after a decision so learners see the consequences (defaults rising, cannibalization) of shipping too early; spaced review of missed patterns; and a manager view that aggregates a team's logs. 79 tests.

## Review pass against the assignment and course lessons (Dec 9)

| Finding | Change | Principle |
|---|---|---|
| The rubric scores whether the app "visibly enacts principles ... in how it actually behaves, not only in what the report claims". | A **design notes** toggle (sidebar, or `?notes=1`) adds a short note to each feature naming the principle behind it: 19 notes, from the advance organizer on the start page to the SAMR framing of the guide arm. Off by default, so learners don't see it. | Making design rationale inspectable. |
| The evaluation had analyses but no stated hypotheses. | Four hypotheses (after-check, transfer, false alarms, calibration), each with the conclusion it would license; secondary analyses labeled exploratory. | Hypotheses, power and sample size. |
| Qualitative data was limited to coded reflections. | Purposeful interviews (4 to 6) and pilot think-alouds, a codebook, and a joint display that integrates them with the numbers. | Qualitative data collection; mixed methods. |
| Finance terms may disadvantage non-analysts. | Scores and item difficulty compared by role as a fairness check. | Measurement fairness. |
| A test of answer positions depended on the random form order. | The test fixes the order. | Test reliability. |

81 tests.

## Final polish from my own run-through (Dec 12)

| Finding | Change | Principle |
|---|---|---|
| "Quick check (before/after)" described timing, not purpose. | Renamed **Baseline check** and **Progress check** in the app ("baseline" is the audience's own analytics vocabulary); the written documents use pre-test and post-test. | Plain, purposeful labels. |
| The baseline showed nothing, so learners got no calibration until the end. | The baseline now shows the score next to the learner's own estimate, and suggests where to start: Learn the basics after a weak start, or straight to Scenario 1. | Calibration; expertise reversal (routing). |
| Some learners want to learn from their misses at once; others benefit from meeting the scenarios' traps unprepared. | Answer explanations are optional, with the trade-off stated; the choice is logged and treated as a covariate in the evaluation. | Autonomy (self-determination theory); measurement validity. |
| "Analyst: look here" and "Your selection" labels printed on top of each other when they covered the same weeks. | Each shading type labels a different corner. | Legibility. |
| Rationales required 15 words. | Lowered to 10. | Reduce extraneous load; the rubric judges reasoning, not length. |
| After Scenario 3 there was no button onward. | A button leads to the Progress check. | Visibility of system status; flow. |
| Submitting the reflection sent learners to another page for results. | Results, the checklist and the log download now appear in place, with a link to the full results page. | Fewer steps. |
| The checklist was a Markdown file. | A formatted two-page PDF with more content: three checklists, a seven-pattern reference, a measurement plan template to fill in, and a decision guide. Built from course.json by `generator/make_checklist.py`. | Job aid for transfer. |

84 tests.

## Known limitations (candidates for future work)

* **Flags are chart-level, not line-level.** On multi-line charts (default rate by product), a flag cannot specify which
  product's line the learner means. Credit is given for the right chart, weeks, and issue type.
* **Small-sample noise** in narrow segments (for example, near-prime Flex 4 Plus defaults) produces wiggles that
  learners may flag. This is realistic and is scored as a false alarm, but it may need a note in the briefing if
  testers find it unfair.
* **Progress lives in the browser tab.** Refreshing clears it; learners are told to download their log first.
* **The single confidence rating is per scenario, not per concept.** The blind-spot pattern infers concepts from what was missed; a learner who is sure about one issue but unsure about another cannot say so.
* **The two check forms have not been piloted for equal difficulty.** Planned before the main study.
* **Rationales are self-assessed.** Expert scoring of rationales happens in the evaluation, not in the app.
