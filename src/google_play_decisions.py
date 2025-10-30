import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/processed")
SHORTLIST_CSV = DATA_DIR / "top_cat_shortlist.csv"
DEMAND_COMP_CSV = DATA_DIR / "out_installs_and_num_apps_by_category.csv"
FRESHNESS_CSV = DATA_DIR / "recency_by_category.csv"
RATING_BUCKETS_CSV = DATA_DIR / "rating_bucket_app_count_by_category.csv"

WINABILITY_OUT_CSV = DATA_DIR / "cat_win_ability_ranking.csv"
DECISION_TARGETS_CSV = Path("data/processed/decision_targets.csv")

def create_shortlist_decision_tabel():
    for p in (SHORTLIST_CSV, DEMAND_COMP_CSV, FRESHNESS_CSV, RATING_BUCKETS_CSV):
        if not p.exists() or p.stat().st_size == 0:
            raise SystemExit(f"Missing or empty file: {p}")
    
    short_list = pd.read_csv(SHORTLIST_CSV, low_memory = False, encoding_errors = "ignore")
    expected_cols = {"category", "og_desc_num_installs_index"}
    missing = {c for c in expected_cols if c not in short_list.columns}
    if missing:
        raise SystemExit(f"Missing required column{missing} in shortlist data frame")                    
    
    short_list = short_list.sort_values("og_desc_num_installs_index")

    dc = pd.read_csv(DEMAND_COMP_CSV, low_memory = False, encoding_errors = "ignore")
    need_dc = {"category", "num_apps", "total_installs", "median_installs", "p75_installs"}
    miss_dc = [c for c in need_dc if c not in dc.columns]
    if miss_dc:
        raise SystemExit(f"Demand/competition CSV missing columns: {miss_dc}")
    dc["category"] = dc["category"].astype(str)
    
    fr = pd.read_csv(FRESHNESS_CSV, low_memory = False, encoding_errors = "ignore")
    need_fr = {"category", "percent_of_app_is_0-90d"}
    miss_fr = [c for c in need_fr if c not in fr.columns]
    if miss_fr:
        raise SystemExit(f"Freshness CSV missing columns: {miss_fr}")
    
    rb = pd.read_csv(RATING_BUCKETS_CSV, low_memory=False, encoding_errors="ignore")
    need_rb = {"category", "percentage_top_tier"}
    miss_rb = [c for c in need_rb if c not in rb.columns]
    if miss_rb:
         raise SystemExit(f"Rating buckets CSV missing {miss_rb}")
    
    df = (
     short_list[["og_desc_num_installs_index", "category"]] 
    .merge(dc[["category", "num_apps", "total_installs", "median_installs", "p75_installs"]],on = "category", how = "left")
    .merge(fr[["category", "percent_of_app_is_0-90d"]], on = "category", how = "left")
    .merge(rb[["category", "percentage_top_tier"]], on = "category", how = "left")
    )

    if df["category"].isna().any():
        raise SystemExit("Join produced empty categories — check category keys.")

    return df

def rank_calc(s: pd.Series, higher_is_better: bool):
     r = s.rank(pct = True, method = "average",  na_option = "keep")
     return r if higher_is_better else(1.0 - r)

def compute_winability_scores(df: pd.DataFrame, w_demand: float = 0.35, w_competition: float = 0.25, w_freshness: float = 0.20, w_quality: float = 0.20):
      total_w = w_demand + w_competition + w_freshness + w_quality
      if total_w != 1:
           raise SystemExit(f"Weights must sum to 1.0; got {total_w:.3f}")
      
      df["demand_score"] = rank_calc(df["total_installs"], higher_is_better = True)
      df["competition_score"] = rank_calc(df["num_apps"], higher_is_better = False)
      df["freshness_score"] = rank_calc(df["percent_of_app_is_0-90d"], higher_is_better = True)
      df["quality_score"]   = rank_calc(df["percentage_top_tier"], higher_is_better = True)

      df["winability_score"] = ( w_demand * df["demand_score"] + w_competition * df["competition_score"] + w_freshness * df["freshness_score"] + w_quality * df["quality_score"])

      df["winability_rank"] = df["winability_score"].rank(ascending = False, method = "min").astype("Int64")

      df = df.sort_values(["winability_score", "category"], ascending = [False, True])

      WINABILITY_OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
      df.to_csv(WINABILITY_OUT_CSV, index=False)
      return df

def compute_targets_from_winner(winability_csv: Path = WINABILITY_OUT_CSV, out_csv: Path = DECISION_TARGETS_CSV):
    if not winability_csv.exists() or winability_csv.stat().st_size == 0:
        raise SystemExit(f"Missing or empty file: {winability_csv}")
    
    df = pd.read_csv(winability_csv, low_memory = False, encoding_errors = "ignore")

    required_col = {"category", "median_installs", "p75_installs", "winability_rank"}
    missing = [c for c in required_col if c not in df.columns]
    if missing:
        raise SystemExit(f"Required columns missing: {missing}.")
    
    top = df.sort_values(["winability_rank"], ascending = [True]).head(1)
    
    out = pd.DataFrame({
    "category": top["category"],
    "baseline_weekly_installs": top["median_installs"],
    "goal_weekly_installs": top["p75_installs"]
    })

    out_csv.parent.mkdir(parents = True, exist_ok = True)
    out.to_csv(out_csv, index = False)
    return out


def main():
     df = create_shortlist_decision_tabel()
     compute_winability_scores(df)
     compute_targets_from_winner()

if __name__  ==  "__main__":
    main()
    
