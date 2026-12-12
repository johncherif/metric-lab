# Metric Lab: Evaluation Plan (draft, Milestone 3)

## 1. Question

Does practicing in Metric Lab improve working professionals' ability to measure and judge a digital feature more than studying the same content in written form?

The comparison isolates the contribution of the simulation itself: interactive practice, feedback, and fading support. Content, examples, and time are held as close to equal as possible across the two arms.

**Hypotheses** (stated before any data are collected, each with the conclusion it would license):

| | Hypothesis | Test | If supported | If not supported |
|---|---|---|---|---|
| **H1** (primary) | After adjusting for the pre-test, the Metric Lab arm scores higher on the post-test than the guide arm. | ANCOVA | Practice with feedback adds learning beyond the same content in written form, for this audience. | The content, not the format, may carry the learning; the cheaper guide may serve. |
| **H2** | The Metric Lab arm scores higher on the transfer task (auto-scored parts and rated rationale). | Welch's *t*, rubric scores | The gain carries to an unfamiliar feature. | Gains may be tied to the practiced scenarios. |
| **H3** | The Metric Lab arm does *not* raise false alarms on the sound transfer chart. | Proportion comparison | Higher detection reflects judgment, not blanket suspicion. | Practice made learners over-suspicious; redesign the sound charts and feedback. |
| **H4** | The Metric Lab arm is better calibrated after the course (estimate closer to actual score). | Welch's *t* on calibration error | Feedback improved self-monitoring. | Feedback improved scores but not awareness of them. |

Secondary analyses (misconceptions, usability, motivation, outcome-level gains) are descriptive and labeled exploratory.

## 2. Participants

- **Who:** 20 to 30 volunteers from my professional network, recruited personally and not through any employer channel. They work with dashboards in analytics, product, or business roles, ideally in financial services or fintech. Coworkers and friends who tested earlier versions are excluded, since they have already seen the content.
- **Eligibility:** age 18 or over; reads dashboards or reports at least monthly in their work.
- **Incentive:** none beyond their results summary, to avoid attracting participants who would rush.

## 3. Design and procedure

A two-arm randomized comparison, run entirely online and asynchronously.

1. **Consent.** A consent page explains the purpose, the time (about 70 to 80 minutes, in sessions of the participant's choosing), voluntary participation and the right to stop at any point, and that only an anonymous activity log is collected (no names, emails, or employer data). Participants are told they will be compared on learning, not judged on their job skills.
2. **Assignment.** Participants are randomized by a coin-flip spreadsheet, stratified by self-reported role (analyst vs. product or business), and each receives one link:
   - **Test form order:** within each arm, the app randomly assigns each session Form A before and Form B after, or the reverse, and logs the order (a study link can fix it with `?order=AB` or `?order=BA` to keep the arms balanced). Counterbalancing spreads any difference in form difficulty evenly across arms and keeps it from passing for learning.
   - **Metric Lab arm:** the standard link. The path is: Baseline check (pre-test), Learn the basics, Scenarios 1 to 3, Progress check (post-test), Apply it, Reflect.
   - **Written guide arm:** the same link with `?arm=guide`. Learn the basics and the three scenarios are replaced by one page, *Read the guide*, which covers the same framework, products, seven patterns, scenario memos, charts, and expert reasoning as static text and charts. It is generated from the app's own content files, so the two arms cannot drift apart. Everything else is identical.
3. **Session.** Participants complete the path, then download and send their activity log file (one click on *My results*), and complete a short exit survey: the System Usability Scale and two Intrinsic Motivation Inventory subscales (about four minutes).
4. **Delayed check (optional).** Two weeks later, participants retake the post-test form, to test retention and to partly offset novelty effects.

## 4. Measures

All measures are collected in the app's activity log. The evidence-centered design map in `Assessments.md` lists each observable action and the outcome it is evidence for.

| Measure | Instrument | Outcomes | Both arms? |
|---|---|---|---|
| **Primary: learning gain** | 12-item pre-test and post-test (Baseline and Progress checks in the app), parallel Forms A and B, order counterbalanced | LO1 to LO4 (mostly LO1, LO3) | Yes |
| **Transfer** | Instant Credit Line Increase task: 8 auto-scored parts (plan, chart reading, decision) plus a written rationale | LO2, LO3, LO4 | Yes |
| **Rationale quality** | Analytic rubric (4 criteria, 4 levels), rated by two raters blind to arm | LO4 | Yes |
| **Calibration** | "How many of these 12 did you get right?" after each check, compared with the actual score | Metacognition | Yes |
| **False alarms** | Observations on charts with nothing wrong (scenarios), and charts marked as misleading when sound (transfer task) | LO3 (discrimination) | Transfer: yes; scenarios: Metric Lab arm only |
| **Time on task** | Logged per stage and for the guide (opened to finished) | Control variable | Yes |
| **Misconceptions** | Misconception behind each wrong pre- or post-test answer (every distractor is tagged; "not sure" excluded) | Conceptual change | Yes |
| **Usability** | System Usability Scale (SUS; Brooke, 1996): 10 items, scored 0 to 100, administered after the course | Experience | Yes |
| **Perceived value and competence** | Intrinsic Motivation Inventory (IMI) value/usefulness and perceived competence subscales, adapted wording, 1 to 7 | Motivation | Yes |
| **Experience (in app)** | Reflection: ease (1 to 5), usefulness (1 to 5), difficulty (too easy, about right, too hard), misconception held, first habit | Experience | Yes |
| **Process data** | Observations, patterns chosen, spotted vs. named precisely, hints and timing, coverage confidence | Formative, redesign | Metric Lab arm only |

## 5. Analysis

- **Primary:** ANCOVA on the post-test score with the pre-test score as covariate and arm as the factor. Report the adjusted mean difference with a 95% confidence interval and Hedges' *g*. Interpret effect sizes against education-intervention benchmarks (Kraft, 2020), not generic small/medium/large cutoffs.
- **Transfer:** Welch's *t*-test on the auto-scored transfer parts and on the mean rubric score, each with Hedges' *g* and a 95% CI. Inter-rater agreement on the rubric as Cohen's weighted kappa; disagreements of more than one level are resolved by discussion.
- **Time on task:** compare between arms. If the arms differ substantially, add time as a covariate, as a sensitivity analysis rather than the primary result. This answers Yanze's Milestone 1 peer-review point that a difference could simply reflect more time spent.
- **False alarms:** the rate at which sound charts in the transfer task are marked as misleading, compared between arms. A practice-based arm could raise detection simply by making learners suspicious of every chart; a higher false-alarm rate alongside a higher hit rate would show that, not better judgment. Within the Metric Lab arm, observations on sound scenario charts are reported descriptively.
- **Pre-test feedback choice:** after the pre-test, every participant sees their score and estimate, and may choose to see answer explanations (logged as `baseline_feedback_viewed`). The choice is offered identically in both arms. Its rate is compared between arms, and a sensitivity analysis adds it as a covariate, because seeing the explanations may raise post-test scores apart from the intervention.
- **Form order:** a check that the post-test score does not depend on which form came first; if it does, form order is added as a covariate.
- **Misconceptions:** the proportion of participants still holding each misconception on the post-test, compared between arms, and how many misconceptions held before were absent after. The three this project targets (adoption equals success, volume equals value, no losses yet means low risk) are reported individually. Participants' own answer to the reflection question "which idea did you hold most?" is compared with what their answers show.
- **Usability and motivation:** SUS scores are compared between arms and against the published average of about 68; IMI subscale means are compared between arms. Both instruments are used instead of homemade items because their reliability has been established, and SUS gives a benchmark. They take about four minutes, so they are given in the study's exit survey rather than added to the app's short reflection.
- **Calibration:** absolute difference between estimated and actual post-test score, compared between arms.
- **Outcome-level view:** gains for each learning outcome, descriptively, to see where each arm helps.
- **Qualitative:** reflection answers coded thematically (for example, which misconception participants held, and which check they plan to run first). In addition, 4 to 6 participants (balanced by arm and role, chosen purposefully) take part in a 15-minute interview after the course, and 2 or 3 of them think aloud during Scenario 1 in the pilot. Interviews ask where they got stuck, what changed their mind, and whether they would use the checklist at work. Transcripts are coded with a short codebook drawn from the outcomes and misconceptions, plus open codes for anything unexpected.
- **Mixed-methods integration:** quantitative results say *whether* the arms differ; interviews and think-alouds explain *why* and *for whom*. Each quantitative finding is checked against the qualitative data in a joint display (finding, supporting or contradicting quotes, interpretation).
- **Fairness check:** scores, item difficulty and time are compared by role (analyst vs. product or business). Finance terms such as APR or charge-off could disadvantage non-analysts for reasons unrelated to the skills measured. An item that is much harder for one role at the same overall score is reviewed and reworded.
- **Redesign signal (Metric Lab arm):** which patterns are missed most often, which are spotted but misnamed, and where hints are requested.

## 6. Power, stated honestly

Two-sided alpha = 0.05, 80% power, assumed pre/post correlation r = 0.6 for the ANCOVA.

| Participants per arm | Smallest detectable effect (*t*-test) | With ANCOVA (r = 0.6) |
|---|---|---|
| 10 (20 total) | d = 1.32 | d = 1.06 |
| 15 (30 total) | d = 1.06 | d = 0.85 |
| 20 (40 total) | d = 0.91 | d = 0.73 |

Detecting a medium effect (d = 0.5) would take about 41 participants per arm even with ANCOVA. So with 20 to 30 volunteers, this is a **pilot**: the goal is an effect-size estimate with a confidence interval, plus process data to guide redesign, not a definitive significance test.

## 7. What the results would and would not show

- **A meaningful positive effect** in favor of Metric Lab would support the claim that practice with feedback on realistic data adds value beyond reading the same content.
- **No difference** would suggest that, for this audience, the content matters more than the interactivity; the cheaper written guide might then be preferable, and the logs would show where the simulation is not adding value.
- **Time differences** must be ruled out before crediting the format.

### Limitations

- A small, self-selected sample from one person's network, likely more motivated than typical learners.
- Novelty may inflate engagement with the simulation; the delayed check partly addresses this.
- The checks were written by the designer. Item difficulty has not yet been piloted, and the two forms may not be exactly equal in difficulty. Counterbalancing their order keeps a difference from biasing the comparison between arms, but it still adds noise; piloting both forms with 3 to 5 people and swapping items that differ reduces it.
- Answer explanations for the post-test appear only after the transfer task, so they cannot cue it; but the scenarios (or the guide) necessarily teach the same ideas the transfer task applies. Transfer therefore means applying them to an unfamiliar feature, not discovering them unaided.
- Outcomes are measured on fictional scenarios, not on changes in real launch reviews, which would need a longitudinal field study.
- Participants cannot be blinded to their arm. Raters can, and are.
- **Threats to validity.** *Selection:* volunteers differ from typical learners (limits external validity). *Experimenter effects:* the designer recruits and runs the study; a peer runs sessions where possible, sessions follow a script, and raters are blind to arm. *Diffusion:* participants who know each other may share material; they are asked not to until the study ends. *Measurement:* designer-written items (see above). *Generalizability:* one domain (consumer lending) and one feature type; results would not automatically hold for other domains.

## 8. Ethics

The study follows the Belmont principles covered in the course's Ethics in Researching Learners lecture:

- **Respect for persons:** informed, voluntary participation, with the right to withdraw at any point.
- **Beneficence:** minimal risk, and every participant receives their own results.
- **Justice:** after the study, the written-guide arm is offered Metric Lab, and vice versa.

No personal identifiers are collected, logs are stored only by the researcher, and no employer data is used.

## 9. Pilot status (as of Nov 26)

- The full path, both arms, and all measures are built and covered by automated tests.
- Informal testing so far: two non-analyst testers and a couple of coworkers. They found the experience intuitive and informative, but difficult and long. That feedback drove the primer, the shorter sorting step, partial credit, and the in-context aids.
- **Next:** pilot the two check forms for equal difficulty, then recruit the main sample.

## References

- Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.
- Kraft, M. A. (2020). Interpreting effect sizes of education interventions. *Educational Researcher, 49*(4), 241–253. https://doi.org/10.3102/0013189X20912798
- McAuley, E., Duncan, T., & Tammen, V. V. (1989). Psychometric properties of the Intrinsic Motivation Inventory in a competitive sport setting: A confirmatory factor analysis. *Research Quarterly for Exercise and Sport, 60*(1), 48–58. https://doi.org/10.1080/02701367.1989.10607413
- National Commission for the Protection of Human Subjects of Biomedical and Behavioral Research. (1979). *The Belmont Report.* U.S. Department of Health, Education, and Welfare.
- Shute, V. J. (2011). Stealth assessment in computer-based games to support learning. In S. Tobias & J. D. Fletcher (Eds.), *Computer games and instruction* (pp. 503–524). Information Age.
