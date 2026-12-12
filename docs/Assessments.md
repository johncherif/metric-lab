# Metric Lab: Assessments

All assessments live inside the app (sidebar steps 1, 4, 5, and 6, and in every scenario). This document lists them with answer keys for reviewers and raters.

## Learning outcomes

- **LO1.** Classify a metric's role: success, guardrail, or vanity (Understand)
- **LO2.** Construct a measurement plan: numerator, denominator, time window, and guardrails (Apply)
- **LO3.** Detect misleading patterns in dashboard data (Analyze)
- **LO4.** Recommend ship, iterate, or roll back from the evidence (Evaluate)

## Pre-test and post-test (parallel forms)

In the app these are the *Baseline check* (pre-test) and the *Progress check* (post-test). Twelve selected-response items each. Item *n* of the two forms targets the same outcome and concept in a different context. Every item adds "I'm not sure" as the last option (scored as incorrect) to reduce guessing noise. Options appear in a fixed order in which the correct answer's position is balanced across items. Each form ends with one calibration question: "How many of these 12 do you think you got right?" The order of the forms is counterbalanced: each session is randomly assigned Form A before and Form B after, or the reverse (a study link can fix the order with `?order=AB` or `?order=BA`), and the order is logged. After the pre-test, learners see their score next to their estimate and a suggested starting point. Answer explanations are optional: learners are told the trade-off and choose whether to see them (`baseline_feedback_viewed` is logged, so the evaluation can account for it). The post-test's item-by-item explanations stay hidden until the transfer task is submitted, because they cover the ideas it scores.

| # | Outcome | Concept | Form A | Form B |
|--|----|--------|----------------|----------------|
| 1 | LO1 | vanity | A shopping app adds a "Share to social" button. Which number is a vanity metric for it? **Key:** How many times the button was shown | A bank adds an in-app chat for support questions. Which number is a vanity metric for it? **Key:** How many times the chat widget was displayed |
| 2 | LO1 | guardrail | A meal-kit app launches one-click reordering. Which metric is the best guardrail? **Key:** The rate of cancelled or refunded orders | A bank launches instant card locking in its app. Which metric is the best guardrail? **Key:** Calls to customer service about cards that won't work |
| 3 | LO1 | success | A streaming service turns on autoplay to help people watch more of what they enjoy. Which is the best success metric? **Key:** The share of autoplayed episodes watched past halfway | A grocery app suggests substitutes so fewer orders arrive incomplete. Which is the best success metric? **Key:** The share of orders delivered complete |
| 4 | LO2 | denominator | You want the adoption rate of a new Round-Up savings feature. What belongs in the denominator? **Key:** Customers who were offered Round-Up | You want the click-through rate of a new loan-offer banner. What belongs in the denominator? **Key:** Customers who saw the banner |
| 5 | LO2 | window | A feature launched two weeks ago. A leader asks for its 30-day retention rate. What is the best answer? **Key:** It can't be measured yet: no one has been using it for 30 days | An annual subscription plan launched one month ago. Someone reports its renewal rate as 100%. What is wrong? **Key:** No one has reached a renewal date yet, so the rate can't be measured |
| 6 | LO3 | base_changed | A sign-up rate fell from 8% to 5% in the same week marketing doubled the traffic sent to the page. What is the most likely explanation? **Key:** A larger, less interested group joined the base | A satisfaction score fell the week the survey started going to all customers instead of only recent chat users. What is the most likely explanation? **Key:** The group being surveyed changed |
| 7 | LO3 | segment_reversal | A course's overall completion rate rose this month, but it fell for both new and returning students. How is that possible? **Key:** The mix shifted toward returning students, who always complete more | A delivery app's overall on-time rate rose, but it fell in every city. How is that possible? **Key:** More orders now come from cities that are always more on time |
| 8 | LO3 | novelty | Use of a new feature spiked in launch week, fell by half, then stayed flat for six weeks. What is the fairest judgment? **Key:** Judge it on the flat weeks; the spike was curiosity | New emoji reactions were used heavily in week one, then dropped by 60% and held steady. What is the fairest judgment? **Key:** Judge them on the steady weeks; week one was curiosity |
| 9 | LO3 | threshold | A store offers free shipping on orders of $35 or more. Orders pile up between $35 and $40. What does that show? **Key:** Customers are changing their orders to clear the cutoff | A card offers 2% cash back on purchases of $100 or more. Purchases of $100 to $110 are four times as common as $90 to $99. What does that show? **Key:** Customers are adjusting purchases to clear the cutoff |
| 10 | LO3 | lagging | A new credit line is six weeks old with zero write-offs. What is the best reading? **Key:** It's too early for write-offs; watch early missed payments | A new small-business loan is eight weeks old, and no loans have been charged off. What is the best reading? **Key:** Charge-offs come months later; check early late payments now |
| 11 | LO3 | cannibalization | A bank's new savings account gained $10M in deposits while its older savings account lost $9M. About how much new money came in? **Key:** About $1M | A new premium tier signed up 5,000 customers, and 4,500 of them were already paying for the basic tier. What is the clearest summary? **Key:** Mostly upgrades: about 500 are new to the product |
| 12 | LO4 | decision | A feature's adoption grew after it was opened to a new customer group. That group's complaints doubled; the original group is unchanged. What do you recommend? **Key:** Iterate: keep it, but change how it reaches the new group, and watch complaints | A savings feature's sign-ups rose after it was offered to younger customers, whose overdraft rate then doubled. Older customers are unchanged. What do you recommend? **Key:** Iterate: keep it, but change it for younger customers, and watch overdrafts |

### Misconception map

Every distractor is tagged with the misconception it reflects, so a wrong answer is evidence of a specific belief, not only of a missed item. After the transfer task, *My results* lists the misconceptions behind a learner's wrong answers before and after ("I'm not sure" is not counted).

| Misconception | What it means | Distractors (item: Form A / Form B) |
|------|----------|------|
| Adoption equals success | Counts of people who saw or used a feature say it reached people, not that it worked. Judge success on a rate tied to the goal. | 2: 2/2, 3: 1/2, 12: 1/1 |
| Volume equals value | Gross totals can include business moved from another product, or counts that were never the goal. Ask what is genuinely new. | 3: 1/0, 11: 2/2 |
| No losses yet means low risk | Credit losses and other slow risks appear months after launch. Watch an early warning signal, such as missed payments, in the meantime. | 10: 2/2 |
| Metric roles are interchangeable | A success metric shows the goal was met, a guardrail must not get worse, and a vanity metric looks impressive but decides nothing. Mixing them up leads to the wrong call. | 1: 2/2 |
| Any group will do as the denominator | A rate's denominator should be the people who had the chance to act, such as everyone offered the feature, not all users or only those who acted. | 4: 2/2 |
| A metric can be reported before its window has passed | A 30-day rate needs 30 days of history. Before that, report what can be measured and say when the real number will be available. | 5: 2/2 |
| Every drop means the feature got worse | A rate can fall because a new group joined the base, and usage can fall as launch curiosity fades. Check who is counted and when before calling it failure, or overreacting to one signal. | 6: 1/1, 8: 2/2, 12: 1/1 |
| The total tells the whole story | A total can move opposite to every group inside it when the mix shifts (Simpson's paradox). That is a real pattern, not bad data: look at the segments. | 7: 2/2 |
| Odd patterns are just noise | Bunching at a price, fee or eligibility cutoff, or a sudden shift, usually has a cause worth naming before it is dismissed. | 6: 1/1, 9: 2/2 |

## Transfer task: Apply it: Instant Credit Line Increase

JT Morgan is launching Instant Credit Line Increase (CLI): eligible credit card customers can raise their limit in the app in one tap. Before launch, the product director wants your measurement plan. After eight weeks, she also wants your read of the first results.

**Part A, measurement plan (LO2).** Selected response, auto-scored:

- Success metric (adoption). **Key:** Share of offered customers who accept an increase. A rate with the right denominator: customers who were offered it.
- Engagement or value metric. **Key:** Spending on the card in the 90 days after an increase, compared with similar customers who weren't offered one. It measures added value against a comparison group, not activity.
- Credit-risk guardrail. **Key:** Share of customers with an increase who miss a payment within 60 days. An early, leading risk signal. Charge-offs lag by months, so they can't warn you in time.
- Time window for the risk guardrail. **Key:** By the month the increase was granted, read once 60 days have passed. Group customers by when they got the increase, and only read the rate once the window has passed.

**Part B, review the first eight weeks (LO3).** Part B. Eight weeks after launch. In week 5, the offer was opened to customers with shorter credit histories. Choose the pattern that best explains each chart.

- Acceptance rate (accepted ÷ customers offered). **Key:** The base changed (denominator shift). The offer reached a new, less interested group in week 5. The rate fell because the base changed.
- Missed a payment within 60 days (% of customers with an increase). **Key:** A guardrail metric is getting worse. The credit-risk guardrail is worsening, but only in the new group.
- Card spending per customer with an increase ($ per week). **Key:** Nothing misleading here. Steady. Nothing misleading here.

**Part C, decision (LO4).** What do you recommend for Instant CLI? **Key:** Iterate: keep the feature but change something specific. The feature works for the original group. Rising missed payments in the new group call for tighter eligibility there, with the guardrail watched monthly.

**Written rationale (LO4), rated by reviewers.** Two raters blind to condition score each rationale with the analytic rubric below (the same rubric learners apply to themselves in every scenario). Agreement is reported as Cohen's weighted kappa.

| Criterion | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Framework coverage | Considers only one layer (for example, adoption volume). | Mentions more than one layer but does not connect them. | Addresses the relevant layer with at least one success metric and one guardrail. | Weighs success metrics against guardrails and explains how they trade off. |
| Metric definition quality | Uses counts or vague terms ("usage is up"). | Uses rates but without a clear denominator. | Uses rates with clear, appropriate denominators. | Uses well-defined rates and checks that the denominator stayed comparable over time. |
| Guardrail selection | No guardrail considered. | Names a guardrail but does not check it. | Checks a relevant guardrail and reports its direction. | Checks the most relevant guardrail and states a threshold that would change the decision. |
| Decision rule clarity | Decision stated without reasons. | Reasons given but not tied to the evidence. | Decision follows from the cited evidence. | Decision follows from the evidence and names what would change it or what to monitor next. |

Levels follow the SOLO taxonomy: one factor (1), several unconnected factors (2), factors connected into a justified decision (3), and a decision rule that reaches beyond this case (4).

## Reflection and survey

- Which idea had you most wrong (or most unsure) before you started? (What makes a metric a success, guardrail, or vanity metric, Rates moving because the group being counted changed, Totals disagreeing with every group (Simpson's paradox), Launch spikes that fade, Behavior bunching at a cutoff, Risk that only shows up later, Growth that's really business moving from another product, None of these)
- What is the first check you'll run the next time someone shows you a dashboard? (free text)
- The experience was easy to follow. (1 to 5)
- I would use what I practiced here in my work. (1 to 5)
- Overall, the difficulty was: (Too easy, About right, Too hard)

## Evidence-centered design map

Each observable action is mapped in advance to the outcome it is evidence for (Shute, 2011). All are recorded in the downloadable activity log.

| Observable action | Where | Logged as | Outcome | Evidence of |
|---|---|---|---|---|
| Sort six metrics into success, guardrail, vanity | Each scenario, step 2 | `sort_checked` | LO1 | Classifying a metric's role |
| Build a metric from numerator, denominator, window, and name a guardrail | Each scenario, step 2 | `definition_checked` | LO2 | Constructing a measure |
| Mark weeks on a chart and choose the explaining pattern | Each scenario, step 3 | `flag_added`, `flag_scored` | LO3 | Detecting and naming misleading patterns (spotted vs. named precisely) |
| Observations on charts with nothing wrong | Each scenario, step 3 | `flag_scored` (not supported) | LO3 | Discrimination: knowing when not to raise an alarm |
| Hint requests and their timing | Scenarios 1 to 3 | `hint_used` | LO3 (process) | Help-seeking |
| "How sure are you that you spotted everything?" | Each scenario, before submitting | `flags_submitted` (coverage) | Metacognition | Calibration of coverage |
| Recommendation, cited evidence, rationale | Each scenario, step 4 | `decision_submitted` | LO4 | Evaluating trade-offs |
| Self-rating of the rationale | Each scenario, step 4 | `self_assessment` | Metacognition | Calibration of self-assessment |
| Pre- and post-test, with estimate | Steps 1 and 4 | `check_submitted` | LO1 to LO4 | Learning gain; calibration |
| Choosing to see pre-test explanations | Step 1 | `baseline_feedback_viewed` | Process | Help-seeking; a covariate for the gain |
| Distractor chosen on the pre- or post-test | Steps 1 and 4 | `check_submitted` (misconceptions) | LO1 to LO4 | Which misconceptions a learner holds, before and after |
| Transfer task | Step 5 | `transfer_submitted` | LO2, LO3, LO4 | Transfer to a new feature |
| Reflection and survey | Step 6 | `reflection_submitted` | Experience | Perceived ease, usefulness, difficulty; misconception held |
