import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

FIG_DIR = Path("reports/figures")
short_list_cat_path = Path("data/processed/top_cat_shortlist.csv")

required_csvs = [
    Path("data/processed/categories_by_app_count.csv"),
    Path("data/processed/free_vs_paid_app.csv"),
    Path("data/processed/base_rating_stats_by_category.csv"),
    Path("data/processed/high_review_rating_stats_by_category.csv"),
    Path("data/processed/rating_quantile_buckets_by_category.csv"),
    Path("data/processed/rating_quantile_buckets_by_category.csv"),
    Path("data/processed/out_installs_and_num_apps_by_category.csv"),
    Path("data/processed/recency_overall.csv"),
    Path("data/processed/recency_by_category.csv"),
    Path("data/processed/last_updated_stats.csv"),
]

def save_figures_in_figure_folder(fig, file_name : str):
        FIG_DIR.mkdir(parents = True, exist_ok = True)
        fig.tight_layout()
        fig.savefig(FIG_DIR/f"{file_name}.svg", format = "svg")
        fig.savefig(FIG_DIR/f"{file_name}.png", dpi = 800)

def install_stats_and_num_apps_plot(input_csv_path : Path = Path("data/processed/out_installs_and_num_apps_by_category.csv"), output_name : str = "cat_demand_competition", top_n_categories : int = 20):
     required_columns = [
          "category",
          "num_apps",
          "total_installs",
          "median_installs",
          "p75_installs"
     ]

     category_install_and_app_stats = pd.read_csv(input_csv_path, low_memory = False, encoding_errors = "ignore")

     missing_cols = [c for c in required_columns if c not in category_install_and_app_stats.columns]
     if missing_cols:
          for c in missing_cols:
               raise SystemExit(f"Missing required columns for plot{c}\n")
          
     category_install_and_app_stats = category_install_and_app_stats[category_install_and_app_stats["category"] != ""]

     category_install_and_app_stats.dropna(subset = ["category", "total_installs", "num_apps"], inplace = True)

     top_cat_by_installs = (
          category_install_and_app_stats.sort_values("total_installs", ascending = False)
          .head(top_n_categories)
          .reset_index(drop = True)
     )

     fig, (ax_top, ax_bot) = plt.subplots(
           nrows = 2,
           sharex = True,
           figsize = (12, 9),
           gridspec_kw = {"height_ratios" : [2,1]}
     )

     x_positions = range(len(top_cat_by_installs))

     ax_top.bar(
          x_positions,
          top_cat_by_installs['total_installs'],
          width = 0.6,
          label = "Total installs(demand)"
     )

     for cat, num_installs, num_apps in zip(x_positions, top_cat_by_installs["total_installs"], top_cat_by_installs["num_apps"]):

        ax_top.text(
            cat,
            num_installs * 1.01,
            f"{num_apps} apps",
            ha = "center",
            va = "bottom",
            fontsize = 8
        )

     ax_top.set_ylabel("Installs (per category)")
     ax_top.set_title("category demand (total installs) and category competition(number of apps)")
     ax_top.legend(loc="upper right")
     
     ax_bot.scatter(
          x_positions,
          top_cat_by_installs['median_installs'],
          s = 28,
          label = "Median installs per app (baseline)",
          zorder = 3
     )

     ax_bot.scatter(
          x_positions,
          top_cat_by_installs['p75_installs'],
          s = 28,
          label = "75th percentile per app (target)",
          zorder = 3
     )

     ax_bot.set_ylabel("median and 75th percentile installation targets per category")
     ax_bot.set_xticks(x_positions)
     ax_bot.set_xticklabels(top_cat_by_installs["category"], rotation = 45, ha = "right")
     ax_bot.legend(loc="upper right")


     save_figures_in_figure_folder(fig, output_name)
     plt.close(fig)

     num_apps_p40 = float(top_cat_by_installs['num_apps'].quantile(0.40))
     num_installs_p60 = float(top_cat_by_installs['total_installs'].quantile(0.60))

     short_list = (top_cat_by_installs["num_apps"] <= num_apps_p40) & (top_cat_by_installs["total_installs"] >= num_installs_p60)

     short_list_cat = top_cat_by_installs.loc[short_list, ['category', 'total_installs', 'num_apps']]

     short_list_cat_path.parent.mkdir(parents = True, exist_ok = True)
     short_list_cat.to_csv(short_list_cat_path, index = True, index_label = "og_desc_num_installs_index")

     print(f"Cutoffs: (cat <= P40(num_apps)) = {num_apps_p40} and (cat >= p60(total_installs) = {num_installs_p60}")

     print(f"shortlisted categories\n: {short_list_cat}")

def free_vs_paid_for_short_listed_cats(free_vs_paid_by_cat_csv : Path = Path("data/processed/free_vs_paid_app.csv"), shortlisted_columns : Path = short_list_cat_path, output_name : str = "free_vs_paid_for_shortlisted_cat"):
     df = pd.read_csv(free_vs_paid_by_cat_csv, low_memory = False, encoding_errors = "ignore")
     needed_cols = {"category", "num_apps","num_apps_free", "num_apps_paid"}
     missing = [c for c in needed_cols if c not in df.columns]
     if missing:
          raise SystemExit(f"Missing required column{missing} in {df}")  

     short_list = pd.read_csv(shortlisted_columns, low_memory = False, encoding_errors = "ignore")
     expected_cols = {"category", "og_desc_num_installs_index"}
     missing = {c for c in expected_cols if c not in short_list.columns}
     if missing:
          raise SystemExit(f"Missing required column{missing} in shortlist data frame")                    
     
     short_list = short_list.sort_values("og_desc_num_installs_index")
     ordered_shortlisted_cat_by_num_installs = short_list['category'].astype(str).tolist()
     if len(ordered_shortlisted_cat_by_num_installs) == 0:
          print("No shortlisted categpories skipping free vs paid chart for the categories")
          return
     
     df = df[df['category'].isin(ordered_shortlisted_cat_by_num_installs)]
     if df.empty:
          (f"Shortlisted categories: {ordered_shortlisted_cat_by_num_installs} dont exist")
          return
     
     df['category'] = pd.Categorical(df["category"], categories = ordered_shortlisted_cat_by_num_installs, ordered = True)
     df = df.sort_values("category")

     if (df["num_apps"] == 0).any():
          print("All categories must have atleast one app skipping free vs paid chart for the categories")
          return
     
     free_vs_paid_shares_for_cat_df = pd.DataFrame({
          "category" : df['category'],
          "free_share" : df['num_apps_free'] / df['num_apps'],
          "paid_share" :  df['num_apps_paid'] /df['num_apps'],
          "total_apps" : df['num_apps']
     })

     fig, ax = plt.subplots(figsize = (max(10, 0.6 * len(free_vs_paid_shares_for_cat_df)), 5))

     x = range(len(free_vs_paid_shares_for_cat_df))

     ax.bar(
          x, 
          free_vs_paid_shares_for_cat_df["free_share"], 
          width = 0.8, 
          label = "Free"
     )

     ax.bar(
          x,
          free_vs_paid_shares_for_cat_df["paid_share"],
          width = 0.8,
          bottom = free_vs_paid_shares_for_cat_df["free_share"], 
          label = "Paid"
     )

     ax.set_ylim(0, 1)

     ax.yaxis.set_major_formatter(PercentFormatter(1.0))

     ax.set_ylabel("Share of apps(free vs paid)")

     ax.set_title("Free vs paid for shortlisted categories")

     ax.set_xticks(list(x))
     ax.set_xticklabels(
          [f"{c} (n = {n})" for c, n in zip(free_vs_paid_shares_for_cat_df["category"], free_vs_paid_shares_for_cat_df["total_apps"])],
          rotation = 45,
          ha = "right"
     )

     ax.legend(loc = "upper right")

     save_figures_in_figure_folder(fig, output_name)
     plt.close(fig)

def paid_price_quartiles_for_short_listed_cats(paid_stats_by_cat_csv : Path = Path("data/processed/free_vs_paid_app.csv"), shortlisted_columns : Path = short_list_cat_path, output_name : str = "price_stats_for_shortlisted_cat"):
     df = pd.read_csv(paid_stats_by_cat_csv, low_memory = False, encoding_errors = "ignore")
     needed_cols = {"category", "25th_perc_app_price", "median_app_price", "75th_perc_app_price", "num_apps_paid"}
     missing = [c for c in needed_cols if c not in df.columns]
     if missing:
          raise SystemExit(f"Missing required column{missing} in {df}")  

     short_list = pd.read_csv(shortlisted_columns, low_memory = False, encoding_errors = "ignore")
     expected_cols = {"category", "og_desc_num_installs_index"}
     missing = {c for c in expected_cols if c not in short_list.columns}
     if missing:
          raise SystemExit(f"Missing required column{missing} in shortlist data frame")                    
     
     short_list = short_list.sort_values("og_desc_num_installs_index")
     ordered_shortlisted_cat_by_num_installs = short_list['category'].astype(str).tolist()
     if len(ordered_shortlisted_cat_by_num_installs) == 0:
          print("No shortlisted categpories skipping free vs paid chart for the categories")
          return
     
     df = df[df['category'].isin(ordered_shortlisted_cat_by_num_installs)]
     if df.empty:
          print(f"Shortlisted categories: {ordered_shortlisted_cat_by_num_installs} dont exist")
          return
     
     df["category"] = pd.Categorical( df["category"], categories = ordered_shortlisted_cat_by_num_installs, ordered = True
    )
     
     df = df.sort_values("category")

     paid_stats_for_cat_df = pd.DataFrame({
        "category" : df["category"],  
        "p25" : df["25th_perc_app_price"],
        "p50" : df["median_app_price"],
        "p75" : df["75th_perc_app_price"],
        "num_of_paid_apps" : df["num_apps_paid"]
    })
     
     fig, ax = plt.subplots(figsize = (max(10, 0.7 * len(paid_stats_for_cat_df)), 5))
     x = list(range(len(paid_stats_for_cat_df)))

     ax.vlines(x, ymin = paid_stats_for_cat_df['p25'], ymax = paid_stats_for_cat_df['p75'], linewidth = 6, label = "IQR (p25–p75)")
     ax.scatter(x, paid_stats_for_cat_df["p50"], zorder = 3, label = "Median (p50)")

     ax.set_ylabel("Price")
     ax.set_title("Paid app price quartiles (p25–median–p75) — frozen shortlist")
     ax.set_xticks(x)

     ax.set_xticklabels([f"{c} = ({n}paid_apps)" for c,n in zip(paid_stats_for_cat_df['category'], paid_stats_for_cat_df['num_of_paid_apps'])], rotation = 45, ha = "right")

     ax.legend(loc = "upper right")

     save_figures_in_figure_folder(fig, output_name)
     plt.close(fig)

def rating_bucket_viz_for_short_listed_cats(rating_bucket_by_cat_csv : Path = Path("data/processed/rating_bucket_app_count_by_category.csv"), shortlisted_columns : Path = short_list_cat_path, output_name : str = "rating_bucket_viz_for_short_listed_cats"):
     df = pd.read_csv(rating_bucket_by_cat_csv, low_memory = False, encoding_errors = "ignore")
     needed_cols = ["category", "percentage_poor", "percentage_okay", "percentage_good", "percentage_top_tier"]
     missing = [c for c in needed_cols if c not in df.columns]
     if missing:
          raise SystemExit(f"Missing required column{missing} in {df}")  

     short_list = pd.read_csv(shortlisted_columns, low_memory = False, encoding_errors = "ignore")
     expected_cols = {"category", "og_desc_num_installs_index"}
     missing = {c for c in expected_cols if c not in short_list.columns}
     if missing:
          raise SystemExit(f"Missing required column{missing} in shortlist data frame")                    
     
     short_list = short_list.sort_values("og_desc_num_installs_index")
     ordered_shortlisted_cat_by_num_installs = short_list['category'].astype(str).tolist()
     if len(ordered_shortlisted_cat_by_num_installs) == 0:
          print("No shortlisted categpories skipping free vs paid chart for the categories")
          return
     
     df = df[df['category'].isin(ordered_shortlisted_cat_by_num_installs)]
     if df.empty:
          print(f"Shortlisted categories: {ordered_shortlisted_cat_by_num_installs} dont exist")
          return
     
     df["category"] = pd.Categorical(df["category"], categories = ordered_shortlisted_cat_by_num_installs, ordered = True)
     
     bucket_rating_pct_by_cat_df = pd.DataFrame(
          {
               "category" : df["category"],
               "poor" : df["percentage_poor"],
               "okay" : df["percentage_okay"],
               "good" : df["percentage_good"],
               "top_tier" : df["percentage_top_tier"]
          }
     )

     fig, ax = plt.subplots(figsize = (max(10, 0.7 * len(bucket_rating_pct_by_cat_df)), 5))
     x = list(range(len(bucket_rating_pct_by_cat_df)))

     bottom = [0.0] * len(bucket_rating_pct_by_cat_df)

     for bucket in bucket_rating_pct_by_cat_df.drop(columns = ['category']).columns:
          ax.bar(x, bucket_rating_pct_by_cat_df[bucket], bottom = bottom, width = 0.8, label = bucket.replace("_", " ").title())
          bottom = [b + s for b,s in zip(bottom, bucket_rating_pct_by_cat_df[bucket])]

     ax.set_ylim(0, 100)
     ax.set_ylabel("Percentage of entire category each rating bucket covers(per category)")
     ax.set_title("Rating buckets (poor / okay / good / top tier) — frozen shortlist")
     
     ax.set_yticks([0, 25, 50, 75, 100])
     ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])

     ax.set_xticks(x)
     ax.set_xticklabels(bucket_rating_pct_by_cat_df["category"], rotation = 45, ha = "right")
     ax.legend(loc = "upper right")

     save_figures_in_figure_folder(fig, output_name)
     plt.close(fig)

def update_recency_viz_for_shortlisted_cats(update_recency_by_cat_csv : Path = Path("data/processed/recency_by_category.csv"), shortlisted_columns : Path = short_list_cat_path, output_name : str = "update_recency_for_shortlisted_cat"):
     df = pd.read_csv(update_recency_by_cat_csv, low_memory = False, encoding_errors = "ignore")
     needed_cols = ["category", "percent_of_app_is_0-90d", "median_days_of_last_update"]
     missing = [c for c in needed_cols if c not in df.columns]
     if missing:
          raise SystemExit(f"Missing required column{missing} in {df}")  

     short_list = pd.read_csv(shortlisted_columns, low_memory = False, encoding_errors = "ignore")
     expected_cols = {"category", "og_desc_num_installs_index"}
     missing = {c for c in expected_cols if c not in short_list.columns}
     if missing:
          raise SystemExit(f"Missing required column{missing} in shortlist data frame")                    
     
     short_list = short_list.sort_values("og_desc_num_installs_index")
     ordered_shortlisted_cat_by_num_installs = short_list['category'].astype(str).tolist()
     if len(ordered_shortlisted_cat_by_num_installs) == 0:
          print("No shortlisted categpories skipping free vs paid chart for the categories")
          return
     
     df = df[df['category'].isin(ordered_shortlisted_cat_by_num_installs)]
     if df.empty:
          print(f"Shortlisted categories: {ordered_shortlisted_cat_by_num_installs} dont exist")
          return
     
     df["category"] = pd.Categorical(df["category"], categories = ordered_shortlisted_cat_by_num_installs, ordered = True)

     fig, (ax_top, ax_bottom) = plt.subplots(
          nrows = 2,
          sharex = True,
          figsize = (max(10, 0.8 * len(df)), 8),
          gridspec_kw = {"height_ratios" : [1,1]}
     )

     x_positions = list(range(len(df)))

     ax_top.bar(
          x_positions,
          df['percent_of_app_is_0-90d'],
          width = 0.7,
          label = "Updated ≤90 days (%)"
     )

     ax_top.set_ylim(0, 100)
     ax_top.set_ylabel("Updated in last 90 days")
     ax_top.set_yticks([0, 25, 50, 75, 100])
     ax_top.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
     ax_top.set_title("Freshness — same frozen shortlist & order")
     ax_top.legend(loc = "upper right")

     ax_bottom.bar(
          x_positions,
          df['median_days_of_last_update'],
          width = 0.7,
          label = "median days since last update"
     )

     ax_bottom.set_ylabel("Median days since last update")
     ax_bottom.set_xticks(x_positions)
     ax_bottom.set_xticklabels(df['category'], rotation = 45, ha = "right")
     ax_bottom.legend(loc = "upper right")

     save_figures_in_figure_folder(fig, output_name)
     plt.close(fig)



def main():
    missing_files = [m for m in required_csvs if not m.exists()]
    if missing_files:
        for m in missing_files:
            raise SystemExit(f"Missing required csvs:\n {m}\n")
        
    empty_files = [f for f in required_csvs if f.stat().st_size == 0]
    if empty_files:
        for f in empty_files:
            raise SystemExit(f"Files with no content:\n {f} \n")
        
    print("All file present and has content")

    install_stats_and_num_apps_plot()
    free_vs_paid_for_short_listed_cats()
    paid_price_quartiles_for_short_listed_cats()
    rating_bucket_viz_for_short_listed_cats()
    update_recency_viz_for_shortlisted_cats()

if __name__  ==  "__main__":
    main()
    
