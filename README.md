# Should institutional distribution scale outreach?

**Decision • Repair enrollment and verify qualified interest before adding volume.** Across five Apollo sequences, 2,418 of 2,557 emails were delivered (94.56%). The report recorded zero interested emails. Even the sequence with the strongest delivery and open metrics produced no recorded interest.

[Source snapshot](data/apollo_sequences_anonymized.csv) · [Python model](analysis.py) · [Computed metrics](outputs/sequence_metrics.csv) · [Scenario assumptions](data/illustrative_cohorts.csv)

## 1. Locate the delivery loss

**How to read the sequence labels.** The four numeric labels (30033, 93940, 94203 and 92603) are U.S. ZIP codes used to group outreach geographically. Preqin BULK groups prospects by data source. Its audience may overlap the geographic groups, so compare campaign performance without attributing differences to geography alone.

![Undelivered email counts and delivery rates by sequence](https://github.com/user-attachments/assets/a2f2be24-f25b-4e83-b597-6d7bf9953f74)

| Sequence | Sent | Delivered | Delivery | Gap | Raw opens | Interested |
|---|---:|---:|---:|---:|---:|---:|
| 92603 | 1,080 | 1,022 | 94.63% | 58 | 35.3% | 0 (0%) |
| 94203 | 480 | 444 | 92.50% | 36 | 32.0% | 0 (0%) |
| 30033 | 438 | 407 | 92.92% | 31 | 37.8% | 0 (0%) |
| 93940 | 301 | 290 | 96.35% | 11 | 32.5% | 0 (0%) |
| Preqin BULK | 258 | 255 | 98.84% | 3 | 39.6% | 0 (0%) |
| **Five displayed rows** | **2,557** | **2,418** | **94.56%** | **139** | — | **0 (0%)** |

**Prioritize by volume and rate.** 92603 accounts for 41.7% of the gap. Inspect sender and domain concentrations there first. Compare rejection codes and source freshness for 94203, the lowest delivery rate. Together these two explain 94 of 139 undelivered messages (67.6%). Look at permanent bounces, temporary failures, blocks and pending outcomes separately before assigning a cause.

**Scope.** Apollo → Most Effective Email Sequences → Last 12 months, GMT+01:00, captured 14 December 2026. The display limits the report to five sequences. The snapshot represents visible email events, with no claim about unique recipients or all outreach. Delivery is delivered divided by sent. The total uses summed counts. Gap is sent minus delivered. Delivery alone cannot establish inbox placement.

## 2. Diagnose the break between attention and intent

![Bot-inclusive open rates versus interested counts and rates](https://github.com/user-attachments/assets/8bc1cca2-204e-46ea-a4be-7cd6b9146059)

Preqin BULK has 98.84% delivery and 39.6% reported opens. Those readings alone would make it a tempting candidate for expansion. Its zero recorded interest warrants a closer look first.

Apollo includes bots in tracked opens. The tracking-enabled denominators are unavailable, so the analysis preserves displayed rates, omits a pooled open rate and excludes opens from scoring. No open-to-interest ratio can be reconstructed. Zero interested emails does not rule out replies, meetings or off-platform activity.

| Hypothesis | What to examine privately | Decision |
|---|---|---|
| Capture or classification | Reconcile replies against CRM meetings and opportunity records by account, strategy and date | Correct missing labels and quantify disagreements |
| Weak audience fit | Check mandate, ticket range, channel, liquidity needs and fund eligibility | Remove ineligible firms before testing messaging |
| Unclear value or terms | Tag objections involving fees, minimums, liquidity and track record | Test one offer or disclosure change at a time |
| Follow-up breakdown | Measure time from reply to owner assignment, first response and held meeting | Assign an owner and review overdue tasks daily |

## 3. Quantify workflow exposure separately

The supplied Preqin workflow example describes an inactive sender preventing enrollment. This happens **before sending**. Such failures are outside the 139-message gap. The report provides neither an enrollment denominator nor a link from failed attempts to these sequences. No blocked counts, losses or cohort rankings below are observed.

![Illustrative cohort scores before and after restoring workflow reliability](https://github.com/user-attachments/assets/b9c63087-7d10-4ac2-b9a1-091025414ee9)

### Distribution Readiness & Account Prioritization Score

The [illustrative inputs](data/illustrative_cohorts.csv) use 100 hypothetical enrollment attempts per group for easy comparison. Groups are independent examples with no mapping to sequence IDs. In production, assign one primary channel per firm to prevent overlapping RIA and wealth-manager classifications. Apply eligibility, suppression and opt-out rules before prioritizing.

| Input | Default weight | Definition for a production pilot |
|---|---:|---|
| Mandate fit | 35 | Strategy, channel and ticket compatibility |
| Timing | 20 | Proximity to a documented allocation review |
| Verified intent | 20 | Human-confirmed interest or diligence request |
| Delivery health | 15 | Recent delivery percentage on the applicable sending route |
| Reliability | 10 | Successful enrollment share in percent, assuming blocked is the only failure type |

All inputs use 0–100 points. Weights are normalized by their sum. Let r = (attempts − blocked) / attempts. The score is the weighted mean of the five inputs multiplied by r, with an inactive mailbox forcing zero. Reliability therefore influences the model twice, as a quality preference and an executable share. This deliberate conservative penalty can be reduced with `--reliability 0`, which retains the execution gate. A zero score directs the cohort to operations for repair. It says nothing about its commercial attractiveness.

**Worked example.** RIAs have 20 simulated blocks per 100 attempts. The weighted mean is 83.2. Multiplying by 0.8 yields 66.56. Restoring the route and assuming all attempts succeed raises the score to 85.20. In the [default scenario](outputs/scenario_scores.csv), institutional teams move from zero to 89.8 points. This is an upper-bound operational scenario with every other signal fixed. Scores are judgment-based priorities, not calibrated probabilities or expected revenue.

**Operating controls.** Check sender status and authorization before enrollment. Alert the owner on failure, quarantine blocked attempts and validate a small test batch after repair. Deduplicate against successful enrollments, recheck suppressions and review stale records before retrying. Reconcile attempts, successes, failure reasons, sends and delivery by cohort weekly. Preserve attempted and unique-account counts separately.

## 4. Test the commercial proposition

| Cohort | Control | One change to test |
|---|---|---|
| Family offices | General strategy overview | Downside case study with collateral and recovery assumptions |
| Wealth managers | Product summary | Portfolio-fit discussion with liquidity constraints |
| RIAs | Standard fee schedule | Same approved fees with a worked net-of-fee example |
| Institutional investment teams | Introductory meeting invitation | Diligence pack covering underwriting, capacity and governance |

The RIA test measures pricing communication. Actual fee elasticity requires separate approved price variation and comparable eligible firms. No fee sensitivity can be estimated from this snapshot.

**Pilot design.** Randomize eligible firms within channel and fit tier, keeping all contacts at a firm in one arm. Keep sender mix, cadence and follow-up windows comparable. Use qualified meetings held within 30 days per 100 assigned firms as the primary outcome. Count each firm once, including failed enrollments in the denominator. A qualified meeting requires a decision-maker and confirmed strategy and ticket fit. Monitor blocks, opt-outs, complaints and seller hours. Follow diligence starts, funded assets and net fee revenue over the longer sales cycle.

**Scale decision.** Establish a CRM baseline, minimum worthwhile lift, sample size and guardrail thresholds before rollout. Do not scale on opens. Expand only after enrollment and delivery meet the agreed operating thresholds and the trial supports a commercially meaningful improvement in qualified meetings.

## Reproduce

Use Python 3.11 or 3.12 in a virtual environment. No credentials, network calls at runtime or individual records are required.

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python analysis.py
```

For a sensitivity run that removes the extra reliability preference and emphasizes mandate fit, run the following. Each run overwrites the charts, metrics, scores and raw weight settings in outputs. Run the default command again to restore the published scenario.

```bash
python analysis.py --fit 45 --timing 20 --verified-intent 20 --delivery-health 15 --reliability 0
python analysis.py
```

**Privacy boundary.** This project contains only five aggregate sequence labels, displayed metrics and invented cohort assumptions. Keep raw exports, message text, contact information, firm identifiers, proprietary profiles and workflow logs outside the repository.
