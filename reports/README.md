# Choose the Right Category & Set Your GTM Strategy (Google Play) — One-Page Decision Brief

## What this delivers (in one page)
Turns our EDA into decision-ready visuals so you can (1) pick a category to enter and (2) set the go-to-market knobs (pricing, monetization, quality bar, release cadence). All charts come from the cleaned dataset and summary tables we already produced. A single frozen shortlist and left-to-right order makes the whole page scannable.

## What you can decide, today
- **Which category to launch in** (demand(number of installs) vs. crowding(number of apps))  
- **How to monetize** (Free vs. Paid mix)  
- **What “good” pricing looks like** (paid price quartiles)  
- **How high the quality bar is** (ratings mix)  
- **What release cadence you need** (freshness & median days since update)

## Why this matters (business impact)
**1) Size a market you can actually win.**  
See **total installs** (demand) alongside **app counts** (competition) to avoid “small but crowded” traps and focus on large markets with manageable rivalry.

**2) Monetize the way the category actually converts.**  
If a category is overwhelmingly Free, a paid-upfront launch is likely misaligned; plan freemium/ads/IAP instead. The 100% stacked Free vs. Paid chart shows this clearly.

**3) Price with evidence, not guesswork.**  
Use **p25–median–p75** bands for paid apps.  
- **Median** = sensible default price.  
- **IQR (p25→p75)** = mainstream range; shows how aggressive or premium you can be without fighting the market.

**4) Meet the category’s reputation bar.**  
The **ratings mix** (poor/okay/good/top-tier ≥4.5) shows how polished your product must be to look credible and convert. A high top-tier share means users expect excellence; plan the needed polish & support (e.g., in-app review prompts).

**5) Reduce distribution/visibility risk and hidden OPEX.**  
Categories with stronger **update cadence** tend to be safer on policy and quality. Plan a cadence that keeps you compliant and discoverable (target API levels, Android vitals), and budget the QA time.

**Bottom line:** Pick a category that’s big enough, winnable, monetizable, and policy-safe—while quantifying the OPEX to compete (release cadence, QA, vitals).

## Who benefits & how
**Retailers / app publishers**  
- Faster go/no-go: choose a category with proven demand and viable monetization.  
- Higher ROI: align pricing to market quartiles; avoid the “wrong model” launch.  
- Lower CAC risk: quality + freshness support visibility and installs.

**Investors**  
- De-risked thesis: large market + acceptable rivalry + aligned monetization + evidence-based pricing + quality bar + freshness.  
- Operational realism: cadence and QA expectations are explicit.

**Product & engineering**  
- Clear acceptance criteria: target median price (if paid), target ≥4.5 ratings share, and concrete update cadence.  
- Guardrails: plan work to stay within vitals thresholds and required target API levels.

## Decision Summary — Category & Targets

**What we decided**
We will focus on **<Category>**.

**Why this category**
We used a simple points scorecard:
- **Bigger audience** = better (more installs overall).
- **Fewer competing apps** = better.
- **Recently updated apps** = better (shows an active, healthy space).
- **More highly-rated apps** = better (users value quality).

Each factor gets points, then we add them up to make one overall score. The top-scoring category wins.

**Our starting targets (weekly installs)**
- **Baseline:** **<P50 number>**  
  “Baseline” means the *typical* result in this category. (The **median**—the 50th percentile—half of apps do better, half do worse.)
- **Goal:** **<P75 number>**  
  “Goal” means a solid, realistic stretch. (The **75th percentile**—what good performers in this space are already achieving.)

**How to read these**
- Hitting the **Baseline** means we’re performing like a typical app in this category.
- Reaching the **Goal** means we’re performing like the stronger apps in this category.

**Quick quality checks (sanity)**
- The goal number is **higher** than the baseline.
- The chosen category also looks good in our charts (demand high, crowding manageable, good ratings, decent update cadence).

## Visuals (same frozen shortlist/order)
![Demand vs crowding](reports/figures/cat_demand_competition.svg)
![Free vs Paid mix](reports/figures/free_vs_paid_for_shortlisted_cat.svg)
![Paid price quartiles](reports/figures/price_stats_for_shortlisted_cat.svg)
![Ratings quality mix](reports/figures/rating_bucket_viz_for_shortlisted_cats.svg)
![Update recency](reports/figures/update_recency_for_shortlisted_cat.svg)