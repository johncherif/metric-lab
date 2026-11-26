# Measuring a Digital Feature: A Written Guide

*Comparison condition for the Metric Lab evaluation. It covers the same framework, products, lessons, scenarios, patterns, and expert reasoning as Metric Lab, as text and static charts. Suggested time: about 45 minutes, the same as the three Metric Lab scenarios.*

JT Morgan, JT FlexBuy, and all data are fictional.

## 1. The setting

You are an analyst at JT Morgan, a fictional bank that has launched JT FlexBuy, a buy now, pay later feature in its mobile app. Leadership wants to know whether the launch is working.

| Product | Purchase size | Structure | Cost to customer |
|---|---|---|---|
| JT FlexBuy | $50 to $499.99 | 4 monthly installments | 0% interest, no fee |
| JT FlexBuy Plus | $500 and above | 4 monthly installments | 0% interest, 4.5% fee |
| JT FlexBuy Plan | $500 and above | 6, 12, or 24 monthly installments | Fixed interest rate (illustrative 15.99% APR) |

## 2. The framework

Measure a feature in three stages, each feeding the next: **adoption** (are eligible customers trying it?), **engagement** (do they come back?), and **value** (does it create real value, net of losses?).

Within each stage, metrics play one of three roles. **Success metrics** tell you whether the feature is working. **Guardrails** must not get worse while you chase success. **Vanity metrics** look impressive but do not support a decision.

Every rate has a numerator (what you count), a denominator (who could have done it), and a time window. Choose all three deliberately.

## 3. Seven patterns to know

### 1. Metrics have jobs

**In one sentence:** Before you read a number, decide its job: show whether the feature works (success), warn you if something is breaking (guardrail), or just look impressive (vanity).

**Everyday example:** Think of a restaurant. Repeat diners tell you it is working (success). Food complaints must not rise while you grow (guardrail). The number of people who glanced at the menu in the window looks big but tells you almost nothing (vanity).

**At JT FlexBuy:** For JT FlexBuy, the share of eligible customers who open a plan is a success metric. The share who hide the offer is a guardrail. Offer impressions are a vanity metric: they rise whenever the offer is shown more, whether or not anyone uses it.

**What to look for:** If a success metric improves while a guardrail gets worse, the win may not be real.

### 2. A rate is a fraction: watch the bottom

**In one sentence:** Every rate has a top (what you count) and a bottom (who could have done it). If the bottom changes, the rate moves even when nobody's behavior changed.

**Everyday example:** A basketball player's shooting percentage drops when the coach starts letting them take long shots. They did not get worse; they took harder shots.

**At JT FlexBuy:** When FlexBuy was offered to a new, less interested group of customers, the overall plan rate fell. The original customers kept using it just as much.

![Plan rate: everyone shown vs. the original customers only](guide_charts/lesson_denominators.png)

*In week 5 the offer went to many more customers. The overall rate fell; the original group did not change.*

**What to look for:** When a rate suddenly jumps or drops, check whether the bottom of the fraction (customers shown, users, cohort size) jumped in the same week.

### 3. The total can disagree with every group

**In one sentence:** A total can rise while every group inside it falls, if the mix of groups shifts. This is called Simpson's paradox.

**Everyday example:** A hospital that treats more seriously ill patients can have a lower overall survival rate than another hospital, even if it does better for every kind of patient. The overall number reflects who walks in, not how well they are treated.

**At JT FlexBuy:** If more FlexBuy users come from a group that always repeats more often, the overall repeat rate rises even while each group repeats less.

![Repeat rate: two groups and the total](guide_charts/lesson_groups.png)

*Both groups fall, but the total rises, because more and more customers come from Group A.*

**What to look for:** Before trusting a total, split it by segment and see whether each group moves the same way.

### 4. Launch spikes fade

**In one sentence:** Right after a launch, people try new things out of curiosity. Judge a feature on the weeks after the excitement settles.

**Everyday example:** A new gym is packed the first week of January. By March, you see how many people really come.

**At JT FlexBuy:** Plans per active user in launch week is not a fair baseline. Compare weeks after the line flattens.

![Plans per active user after launch](guide_charts/lesson_spikes.png)

*The drop from week 1 is curiosity wearing off. From week 5 on, the feature has settled.*

**What to look for:** Find where the line stops changing, and compare from there.

### 5. Rules create bunching

**In one sentence:** When a fee or rule starts at a cutoff, people change what they do to land on the cheaper side of it.

**Everyday example:** Free shipping on orders over $50 means a lot of carts total $50.10, and very few total $49.

**At JT FlexBuy:** FlexBuy Plus charges a 4.5% fee from $500 up, so purchases pile up just under $500 and thin out just above it.

![Purchases by size](guide_charts/lesson_boundaries.png)

*The pile-up at $450 to $499 and the dip at $500 to $549 come from the fee starting at $500.*

**What to look for:** Compare the counts just below and just above any cutoff. A cliff means the rule is shaping behavior.

### 6. Late results need early warnings

**In one sentence:** Some bad outcomes, like loans written off as unpaid, show up months later. Watch the earliest sign instead of waiting for the final result.

**Everyday example:** A check-engine light comes on long before the car breaks down. 'The car still runs' is not a reason to ignore it.

**At JT FlexBuy:** A loan is usually written off (a charge-off) about four months after payments stop. A 12-week-old product shows zero charge-offs no matter what. A rising share of customers missing their first payment is the early warning.

![Missed first payments vs. charge-offs](guide_charts/lesson_early_warning.png)

*Charge-offs are zero only because it is too early. Missed first payments are climbing.*

**What to look for:** Ask of every good-looking number: could it possibly have changed yet?

### 7. New growth can be old business moving

**In one sentence:** A new product can look successful because customers moved over from something you already sold, not because they are new business.

**Everyday example:** A coffee shop's new cold brew sells well, but iced coffee sales dropped by the same amount. The shop did not really grow.

**At JT FlexBuy:** If interest from FlexBuy Plan rises while credit card interest from the same customers falls, the bank may be swapping one source of revenue for a cheaper one.

![Interest per FlexBuy Plan customer, by product](guide_charts/lesson_cannibalization.png)

*FlexBuy Plan interest rises, but card interest from the same customers falls faster.*

**What to look for:** Look at what the same customers did before, in your other products.

## 4. The launch review, scenario by scenario

Each scenario below shows the memo leadership sent, the charts that matter, what they reveal, and how an expert would decide.

### Scenario 1: Adoption

> **From:** Dana Reyes, Director of Digital Lending, JT Morgan  
> **Subject:** Is FlexBuy adoption on track?
>
> JT FlexBuy launched in the mobile app 12 weeks ago. In week 5 we expanded eligibility to a much larger group of debit and credit customers.
>
> The weekly report says the plan creation rate dropped from about 4.5% to under 3%, and a member of the leadership team has asked whether we should pull the feature.
>
> Before Thursday's launch review, I need your read: is adoption on track, and what should we do next?
>

**In plain words:** More customers were shown FlexBuy, and the share who signed up went down. Your job: work out whether people really like it less, or whether the number is misleading.

**Metrics and their roles:**

- *Plan creation rate among eligible customers shown the offer*: a success metric. This is the core adoption rate: plans created divided by the eligible customers who actually saw the offer. It has a clear denominator, so it can be compared over time, as long as the population stays comparable.
- *Share of eligible customers who have used FlexBuy at least once*: a success metric. Penetration: a cumulative adoption measure with a clear denominator. It shows how much of the reachable market has tried the feature.
- *Offer opt-out rate (customers who hide or decline the offer)*: a guardrail. A guardrail: if it rises, the offer is reaching people who do not want it. Growth bought with a rising opt-out rate can damage the customer relationship.
- *Complaints per 1,000 plans created*: a guardrail. A guardrail normalized by volume. Raw complaint counts rise with any growth; complaints per 1,000 plans tell you whether the experience is getting worse.
- *Offer impressions*: a vanity metric. Impressions rise whenever the offer is shown to more people, whether or not anyone uses it. On its own it measures reach, not adoption.
- *Total sign-ups since launch*: a vanity metric. A cumulative count with no denominator. It can only go up, so it cannot tell you whether adoption is improving or slowing.

**What the dashboard shows:**

**The plan creation rate fell because the base changed** (The base changed (denominator shift), weeks 5 to 12)

![Plan creation rate (plans ÷ customers shown the offer)](guide_charts/scenario1_s1_base.png)

Eligibility was expanded in week 5. Roughly 52,000 newly eligible customers a week started seeing the offer, and they convert at about 1.4%, versus about 4.5% for the original base. The blended rate fell even though the original base kept improving. Filter the dashboard to 'Originally eligible' to see it.

**The offer opt-out rate (a guardrail) more than doubled** (A guardrail metric is getting worse, weeks 5 to 12)

![Offer opt-out rate (opt-outs ÷ customers shown the offer)](guide_charts/scenario1_s1_optout.png)

Newly eligible customers opt out of the offer at about 2.2%, versus 0.6% for the original base. A rising opt-out rate signals the offer is reaching people who do not want it, which can harm the customer relationship even while plan counts grow.

Not every chart shows a problem: part of the job is knowing when not to raise an alarm.

**How an expert would decide:** Iterate. The drop in the plan creation rate from about 4.5% to under 3% is a denominator effect, not a loss of interest: eligibility expansion in week 5 roughly doubled the customers shown the offer, and the newly eligible group converts at about 1.4%. Among originally eligible customers, the rate held near 4.5% and edged up, so the feature is working for its intended audience and should not be pulled. However, the expansion has a cost: the offer opt-out rate rose from about 0.6% to about 1.5%, driven by the new group. I recommend keeping FlexBuy live, reporting adoption separately for each eligibility cohort going forward, and narrowing or re-targeting the offer for newly eligible customers. If the opt-out rate in the new cohort does not fall below 1% within four weeks of re-targeting, we should restrict eligibility back toward the original base.

### Scenario 2: Engagement

> **From:** Marcus Lee, Head of Digital Marketing, JT Morgan  
> **Subject:** Engagement is growing. Can we double the FlexBuy budget?
>
> FlexBuy has been live for 12 weeks. Our dashboard shows the repeat-plan rate climbing steadily, and plans per active user were very strong in the first weeks.
>
> I'd like to double the FlexBuy marketing budget next quarter to accelerate this momentum.
>
> Before I take this to the VP, can you confirm that engagement is really growing and that this is the right move?
>

**In plain words:** The overall repeat-use number is going up, and leadership wants to spend more. Your job: check whether customers are really coming back more, or whether the total is hiding something.

**Metrics and their roles:**

- *Repeat-plan rate: first-time users who open a second plan within 90 days*: a success metric. The core engagement measure. It has a defined cohort (first-time users) and a defined window (90 days), so it can be compared across weeks and segments.
- *Share of FlexBuy users with a plan in the last 30 days*: a success metric. An activity rate: of everyone who has used FlexBuy, how many are still using it. It separates ongoing engagement from one-time trial.
- *Customers who turn FlexBuy off in settings, per 1,000 users*: a guardrail. A guardrail for annoyance: customers actively opting out of the feature. It must not rise as engagement efforts increase.
- *Total plans since launch*: a vanity metric. A cumulative count that can only rise. It cannot show whether customers are coming back more or less often.
- *Average time spent on the FlexBuy screen*: a vanity metric. More time on a screen can mean confusion as easily as interest. It does not tell you whether customers return to use the product.
- *Taps on the FlexBuy button*: a vanity metric. Taps measure curiosity or accidental clicks, not repeat use of the product.

**What the dashboard shows:**

**Repeat use is falling in every segment, even though the total is rising** (Groups tell a different story than the total (Simpson's paradox), weeks 1 to 12)

![Repeat-plan rate (2+ plans within 90 days of the first)](guide_charts/scenario2_s2_simpson.png)

The blended repeat-plan rate rises from about 25% to about 29%, but filter by segment: existing cardholders fall from about 40% to 33%, and new-to-credit customers from about 19% to 14%. The total rises only because the mix shifted toward existing cardholders, who repeat more. Engagement is getting worse, not better.

**Early plans per user were a launch spike** (Early spike that fades (novelty effect), weeks 1 to 4)

![Plans per active FlexBuy user (weekly)](guide_charts/scenario2_s2_novelty.png)

Plans per active user started near 2.0 in week 1 and settled at about 1.15 by week 5. The launch weeks reflect curiosity and promotion. Judge engagement on the steady-state weeks, not on a comparison with week 1.

**Purchases bunch just below the $500 fee threshold** (Behavior bunches at a rule boundary (threshold effect), weeks 1 to 12)

![Purchases just below and just above $500 (weekly)](guide_charts/scenario2_s2_threshold.png)

About three times as many purchases fall between $450 and $499.99 as between $500 and $549.99. Purchase sizes do not naturally drop off a cliff at $500; customers are keeping purchases under the threshold to avoid the 4.5% FlexBuy Plus fee. The product rule is shaping behavior, which matters for any fee or pricing decision.

Not every chart shows a problem: part of the job is knowing when not to raise an alarm.

**How an expert would decide:** Iterate, and hold the budget increase. The claim that engagement is growing is a Simpson's paradox: the blended repeat-plan rate rose from about 25% to 28% only because the customer mix shifted toward existing cardholders, who repeat more. Within both segments, repeat use fell, from about 40% to 34% for existing cardholders and from about 19% to 14% for customers new to JT Morgan credit. Doubling marketing would mainly add customers whose repeat use is declining. The very high plans per active user in weeks 1 to 3 was a launch spike; the steady state is about 1.15 and flat. Autopay enrollment rising from about 34% to 53% is a genuine positive. Separately, roughly three times as many purchases fall between $450 and $499.99 as between $500 and $549.99, so customers are working around the 4.5% FlexBuy Plus fee; I would test a lower or tiered fee before scaling. Next steps: report repeat rates by segment, investigate why repeat use is falling, and revisit the budget once the within-segment repeat rate has been stable for four consecutive weeks.

### Scenario 3: Value

> **From:** Priya Shah, Finance Business Partner, JT Morgan  
> **Subject:** FlexBuy Plan expansion for the quarterly business review
>
> Volume financed through FlexBuy has more than doubled in 12 weeks, and FlexBuy Plan, our longer installment plan with interest, is the biggest contributor.
>
> Charge-offs are at zero so far. Finance proposes expanding FlexBuy Plan to all near-prime customers next quarter.
>
> Please review the value dashboard and give me your recommendation before the review.
>

**In plain words:** FlexBuy Plan is growing fast and no loans have been written off yet. Your job: check whether it is really making money safely, or whether the problems just have not shown up yet.

**Metrics and their roles:**

- *Volume financed by product, net of expected losses*: a success metric. The value measure that matters: volume adjusted for the losses it is expected to bring. Reading it by product shows which products create value.
- *Net revenue per plan (fees, interest, and interchange minus funding cost and losses)*: a success metric. Unit economics. It shows whether each plan creates value after costs, which gross volume cannot.
- *On-time installment rate*: a success metric. Healthy repayment is part of value for both the bank and the customer. It is a rate with a clear denominator: installments due.
- *First-payment default rate (first installment missed)*: a guardrail. The key early-warning guardrail for credit products. It appears within weeks, long before charge-offs.
- *Card revolving balances moved into FlexBuy Plan*: a guardrail. A cannibalization guardrail. Balances that move from a higher-rate card to FlexBuy Plan are existing borrowing at a lower rate, not new value.
- *Gross volume financed (no adjustment for losses)*: a vanity metric. Gross volume rewards lending more regardless of whether it will be repaid. It overstates value whenever risk or cannibalization is rising.

**What the dashboard shows:**

**Early defaults are rising in near-prime FlexBuy Plan, while charge-offs still read zero** (Risk appears late; an early warning signal is rising (lagging indicator), weeks 7 to 12)

![First-payment default rate by product](guide_charts/scenario3_s3_lagging.png)

Charge-offs cannot appear until about 120 days past due, so a zero charge-off rate 12 weeks after launch says nothing about credit quality. The early-warning signal is the first-payment default rate: for near-prime FlexBuy Plan customers it rose from about 1.8% to over 6% by week 12. Filter to 'Near-prime (below 720)' to see it clearly.

**FlexBuy Plan growth is partly moved from card balances** (Growth taken from another product (cannibalization), weeks 4 to 12)

![Weekly interest income per FlexBuy Plan customer](guide_charts/scenario3_s3_cannibal.png)

Weekly card interest per FlexBuy Plan customer fell from about $21 to under $10, while FlexBuy Plan interest per customer held near $14. Customers are moving balances from a roughly 24% card APR to a 15.99% FlexBuy Plan. Part of the 'new' volume is existing borrowing at a lower rate, so net value is lower than gross volume suggests.

Not every chart shows a problem: part of the job is knowing when not to raise an alarm.

**How an expert would decide:** Iterate: do not expand FlexBuy Plan to all near-prime customers; tighten it instead. Volume financed more than doubled, but gross volume overstates value in two ways. First, credit risk is building where losses cannot yet be seen. Charge-offs read 0% only because none can occur until about 120 days past due. The leading indicator, the first-payment default rate, rose for near-prime FlexBuy Plan customers from about 1.8% to over 6% by week 12, while prime customers and the four-installment products (FlexBuy and FlexBuy Plus) stayed near 1% to 2%. Second, part of FlexBuy Plan volume is cannibalized: weekly card interest per FlexBuy Plan customer fell from about $21 to about $9 as customers moved balances from a roughly 24% card APR to the 15.99% plan. I recommend keeping FlexBuy and FlexBuy Plus as they are, pausing new near-prime FlexBuy Plan approvals or limiting them to the 6-month term, and reporting FlexBuy value net of expected losses and cannibalized card interest. If the near-prime first-payment default rate stays above 3% after the change, FlexBuy Plan should be withdrawn from that segment.

## 5. Checks to run on any dashboard

- Did the denominator change? Compare the rate with the size of its base.
- Does the pattern hold in every segment? Filter before concluding.
- Is this a steady state, or a launch spike? Judge on settled weeks.
- Is the signal early or late? Prefer leading indicators for risk.
- Did a guardrail get worse while the success metric improved?

These checks are habits that improve with practice, not a talent you either have or do not. Each miss above points to a check you can add to your routine.
