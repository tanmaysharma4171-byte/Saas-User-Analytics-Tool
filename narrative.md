# SaaS Analytics — Business Narrative
*Based on 500 signups, Jan–Mar 2026, across 5 acquisition channels (synthetic data)*

## 1. Where the funnel leaks

Signup → Activation → Paid → Retained:

| Stage | Users | Conversion from prior stage |
|---|---|---|
| Signed up | 500 | — |
| Activated (used a core feature in 7 days) | 304 | 61% |
| Subscribed | 109 | 36% |
| Retained past 30 days | 109 | ~100% |

**The biggest leak is activation → paid, not signup → activation.** Losing 39% of people before they even try the product is normal; losing 64% of *engaged* users before they pay is the expensive one, because these are people who already found value and still didn't convert. That points at pricing, paywall placement, or a missing "aha moment" prompt at the point of activation — worth a pricing-page or in-app upgrade-prompt experiment before anything else.

## 2. Which channel to invest in

| Channel | Signups | Activation | Churn | Avg CAC | Avg LTV (to date) | LTV:CAC |
|---|---|---|---|---|---|---|
| Organic | 143 | 69% | 10.5% | $5 | $55 | **11.0x** |
| Referral | 78 | 76% | 3.4% | $15 | $42 | 2.8x |
| Email | 44 | 45% | 25.0% | $10 | $19 | 1.9x |
| Paid Search | 126 | 57% | 4.6% | $45 | $67 | 1.5x |
| Paid Social | 109 | 50% | 0.0%* | $60 | $59 | **1.0x** |

*\*Paid Social's 0% churn is an artifact of a small, recent cohort — not yet a reliable signal.*

**Recommendation: shift budget toward Referral, and treat Paid Social as break-even at best.**

- **Organic** is the standout (11x LTV:CAC), but it isn't really a lever you can "invest more" in directly — it's a byproduct of product-led growth, SEO, and word of mouth. The actionable move is to invest in whatever drives *Referral*, since Referral is the best channel you can actually turn a dial on: highest activation rate (76%), lowest churn (3.4%), and a healthy 2.8x LTV:CAC. A lightweight referral incentive program is the highest-confidence next dollar to spend.
- **Paid Search** brings in real volume with a respectable LTV:CAC (1.5x) — keep it, but it's not where incremental budget should go first.
- **Paid Social** is roughly paying for itself and no more (1.0x), with the lowest activation rate of any channel (50%) driving weaker downstream conversion. Before spending more here, fix activation for this channel's traffic (better onboarding tailored to social-driven signups) rather than just buying more of it.
- **Email** has the worst churn by far (25%) on a small base — likely a list-quality problem, not a channel-strategy problem. Not worth scaling until that's diagnosed.

## 3. Retention as a lever

Current blended monthly churn is **6.4%**. Holding new-business pace constant, an illustrative 12-month projection shows what closing that gap to **4.0%** (roughly Referral's churn rate, i.e. achievable if the whole book behaved like the best channel) would do:

| Scenario | MRR at month 12 | ARR at month 12 |
|---|---|---|
| Current churn (6.4%) | $12,407 | $148,879 |
| Improved churn (4.0%) | $14,431 | $173,174 |

That's roughly **+$24,000 in ARR (+16%)** from retention alone, with zero change in acquisition spend. *(Illustrative model: holds the new-MRR pace from the observed 3 months constant and only varies churn — a simplification, but it isolates the size of the retention lever.)*

## 4. The one-sentence takeaway

Growth isn't a signup problem or a mid-funnel-drop-off problem — it's a **pay-and-stay** problem: activated users are aggressively not converting to paid outside of Referral, and churn is the biggest single ARR lever on the table before spending another dollar on Paid Social.
