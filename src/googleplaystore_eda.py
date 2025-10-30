import pandas as pd
from pathlib import Path

PROCESSED_CSV = Path("data/processed/googleplaystore_cleaning.csv")
OUT_CATEGORIES_CSV = Path("data/processed/categories_by_app_count.csv")
OUT_FREE_VS_PAID_APP_CSV = Path("data/processed/free_vs_paid_app.csv")
OUT_PAID_APP_PRICE_STATS_CSV = Path("data/processed/paid_app_price_stats.csv")
OUT_BASE_RATING_STATS_BY_CAT_CSV = Path("data/processed/base_rating_stats_by_category.csv")
OUT_HIGH_REVIEW_RATING_STATS_BY_CAT_CSV = Path("data/processed/high_review_rating_stats_by_category.csv")
OUT_RATING_BUCKET_APP_COUNT_BY_CAT_CSV = Path("data/processed/rating_bucket_app_count_by_category.csv")
OUT_RATING_QUANTILE_BUCKETS_BY_CAT_CSV = Path("data/processed/rating_quantile_buckets_by_category.csv")
OUT_INSTALLS_AND_NUM_APPS_BY_CATEGORY = Path("data/processed/out_installs_and_num_apps_by_category.csv")
OUT_RECENCY_UPDATE_OVERALL = Path("data/processed/recency_overall.csv")
OUT_RECENCY_UPDATE_BY_CATEGORY = Path("data/processed/recency_by_category.csv")
OUT_LAST_UPDATED_STATS_CSV = Path("data/processed/last_updated_stats.csv")




REQUIRED_COLUMNS = ["category", "type", "price", "rating", "installs", "last_updated"]
MIN_NUM_REVIEWS = 100

RATING_BINS = [1.0, 3.0, 4.0, 4.5, 5.01]
RATING_BINS_LABELS = ["poor", "okay", "good", "top_tier"]

LAST_UPDATE_DATE_BINS = [0, 91, 181, 366, 10**9]
LAST_UPDATE_DATE_BINS_LABEL = ["0-90d", "91-180d", "181-365d", ">365d"]


def main():
    if not PROCESSED_CSV.exists():
        raise SystemExit("Required processed csv not found")
    
    OUT_CATEGORIES_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_FREE_VS_PAID_APP_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_PAID_APP_PRICE_STATS_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_BASE_RATING_STATS_BY_CAT_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_HIGH_REVIEW_RATING_STATS_BY_CAT_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_RATING_BUCKET_APP_COUNT_BY_CAT_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_RATING_QUANTILE_BUCKETS_BY_CAT_CSV.parent.mkdir(parents = True, exist_ok = True)
    OUT_INSTALLS_AND_NUM_APPS_BY_CATEGORY.parent.mkdir(parents = True, exist_ok = True)
    OUT_RECENCY_UPDATE_OVERALL.parent.mkdir(parents = True, exist_ok = True)
    OUT_RECENCY_UPDATE_BY_CATEGORY.parent.mkdir(parents = True, exist_ok = True)
    OUT_LAST_UPDATED_STATS_CSV.parent.mkdir(parents = True, exist_ok = True)

    
    df = pd.read_csv(PROCESSED_CSV, low_memory = False, encoding_errors = "ignore")
        
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise SystemExit(f"Required attributes not found in processed data set {missing}")
    
    print("Number Rows and columns of processed df: ", df.shape)
    print("Processed csv info:\n")
    df.info()

    num_of_apps_per_category = (
        df["category"].value_counts(dropna = False)
        .rename_axis("category")
        .reset_index(name = "num_apps")
    )

    print("Top categories based on number of apps under it\n: ", num_of_apps_per_category.head())

    num_nans = num_of_apps_per_category.loc[num_of_apps_per_category["category"].isna(), "num_apps"].sum()

    if num_nans > 0:
        print("Number of apps without category basically nan is: ", num_nans)

    num_of_apps_per_category.to_csv(OUT_CATEGORIES_CSV, index = False)    


    free_vs_paid_by_category_df = num_of_apps_per_category.copy()

    for cat in free_vs_paid_by_category_df['category']:
        if pd.isna(cat):
            free_and_paid_type_in_cat = df.loc[df['category'].isna(), 'type']
            total_num_apps_in_cat = free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), 'num_apps'].sum()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(),'num_apps_free'] = free_and_paid_type_in_cat.eq('Free').sum()
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), 'num_apps_paid'] = free_and_paid_type_in_cat.eq('Paid').sum()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(),'percentage_free'] = float(free_and_paid_type_in_cat.eq('Free').sum() / total_num_apps_in_cat) * 100
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), 'percentage_paid'] = float(free_and_paid_type_in_cat.eq('Paid').sum() / total_num_apps_in_cat) * 100

            paid_prices_in_cat = df.loc[df["category"].isna() & df["type"].eq("Paid"), "price"].dropna()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), "25th_perc_app_price"] = float(paid_prices_in_cat.quantile(0.25))
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), "median_app_price"] = float(paid_prices_in_cat.median())
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'].isna(), "75th_perc_app_price"] = float(paid_prices_in_cat.quantile(0.75))

        else:
            free_and_paid_type_in_cat = df.loc[df['category'] == cat, 'type']
            total_num_apps_in_cat = free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, 'num_apps'].sum()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, 'num_apps_free'] = free_and_paid_type_in_cat.eq('Free').sum()
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, 'num_apps_paid'] = free_and_paid_type_in_cat.eq('Paid').sum()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, 'percentage_free'] = float(free_and_paid_type_in_cat.eq('Free').sum() / total_num_apps_in_cat) * 100
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, 'percentage_paid'] = float(free_and_paid_type_in_cat.eq('Paid').sum() / total_num_apps_in_cat) * 100

            paid_prices_in_cat = df.loc[(df["category"] == cat) & df["type"].eq("Paid"), "price"].dropna()

            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, "25th_perc_app_price"] = float(paid_prices_in_cat.quantile(0.25))
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, "median_app_price"] = float(paid_prices_in_cat.median())
            free_vs_paid_by_category_df.loc[free_vs_paid_by_category_df['category'] == cat, "75th_perc_app_price"] = float(paid_prices_in_cat.quantile(0.75))


    free_vs_paid_by_category_df.to_csv(OUT_FREE_VS_PAID_APP_CSV, index = False)



    base_rating_stats_by_category_df = num_of_apps_per_category.copy()

    for cat in base_rating_stats_by_category_df["category"]:
        if pd.isna(cat):
            base_ratings = df.loc[df["category"].isna(), "rating"]
            cat_selected = base_rating_stats_by_category_df["category"].isna()
        else:
            base_ratings = df.loc[df["category"] == cat, "rating"]
            cat_selected = base_rating_stats_by_category_df["category"] == cat

        rating_null_count = int(base_ratings.isna().sum())
        total_rows_count = int(len(base_ratings))
        rated_only = base_ratings.dropna()
        min_rating = float(rated_only.min())
        p25_rating = float(rated_only.quantile(0.25))
        mean_rating = float(rated_only.mean())
        median_rating = float(rated_only.median())
        p75_rating = float(rated_only.quantile(0.75))
        max_rating = float(rated_only.max())
        iqr_rating = float(p75_rating - p25_rating)
        std_rating = float(rated_only.std(ddof = 1))

        base_rating_stats_by_category_df.loc[cat_selected, "rated_apps_count"] = int(len(rated_only))
        base_rating_stats_by_category_df.loc[cat_selected, "rated_apps_perc"] = float(int(len(rated_only)) / total_rows_count) * 100
        base_rating_stats_by_category_df.loc[cat_selected, "non_rated_apps_count"] = rating_null_count
        base_rating_stats_by_category_df.loc[cat_selected, "non_rated_apps_perc"] = float(rating_null_count / total_rows_count) * 100
        base_rating_stats_by_category_df.loc[cat_selected, "smallest_app_rating"] = min_rating
        base_rating_stats_by_category_df.loc[cat_selected, "25th_perc_app_rating"] = p25_rating
        base_rating_stats_by_category_df.loc[cat_selected, "mean_app_rating"] = mean_rating
        base_rating_stats_by_category_df.loc[cat_selected, "median_app_rating"] = median_rating
        base_rating_stats_by_category_df.loc[cat_selected, "75th_perc_app_rating"] = p75_rating
        base_rating_stats_by_category_df.loc[cat_selected, "max_app_rating"] = max_rating
        base_rating_stats_by_category_df.loc[cat_selected, "variability_in_middle_50perc_rating"] = iqr_rating
        base_rating_stats_by_category_df.loc[cat_selected, "average_spread_from_mean_rating"] = std_rating

    print("Base_rating_stats_by_category:\n", base_rating_stats_by_category_df.head())
    base_rating_stats_by_category_df.to_csv(OUT_BASE_RATING_STATS_BY_CAT_CSV, index = False)

    high_review_rating_stats_by_category_df = num_of_apps_per_category.copy()
    

    for cat in high_review_rating_stats_by_category_df["category"]:
        if pd.isna(cat):
            high_review_base_ratings = df.loc[df["category"].isna() & df["reviews"].ge(MIN_NUM_REVIEWS), "rating"]
            cat_selected = high_review_rating_stats_by_category_df["category"].isna()
        else:
            high_review_base_ratings = df.loc[(df["category"] == cat) & df["reviews"].ge(MIN_NUM_REVIEWS), "rating"]
            cat_selected = high_review_rating_stats_by_category_df["category"] == cat

        high_review_rating_null_count = int(high_review_base_ratings.isna().sum())
        high_review_total_rows_count = int(len(high_review_base_ratings))
        high_review_rated_only = high_review_base_ratings.dropna()
        high_review_min_rating = float(high_review_rated_only.min())
        high_review_p25_rating = float(high_review_rated_only.quantile(0.25))
        high_review_mean_rating = float(high_review_rated_only.mean())
        high_review_median_rating = float(high_review_rated_only.median())
        high_review_p75_rating = float(high_review_rated_only.quantile(0.75))
        high_review_max_rating = float(high_review_rated_only.max())
        high_review_iqr_rating = float(high_review_p75_rating - high_review_p25_rating)
        high_review_std_rating = float(high_review_rated_only.std(ddof = 1))

        high_review_rating_stats_by_category_df.loc[cat_selected, "rated_apps_count"] = int(len(high_review_rated_only))
        high_review_rating_stats_by_category_df.loc[cat_selected, "rated_apps_perc"] = float(int(len(high_review_rated_only)) /  high_review_total_rows_count) * 100
        high_review_rating_stats_by_category_df.loc[cat_selected, "non_rated_apps_count"] = high_review_rating_null_count
        high_review_rating_stats_by_category_df.loc[cat_selected, "non_rated_apps_perc"] = float(high_review_rating_null_count /  high_review_total_rows_count) * 100
        high_review_rating_stats_by_category_df.loc[cat_selected, "smallest_app_rating"] = high_review_min_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "25th_perc_app_rating"] = high_review_p25_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "mean_app_rating"] = high_review_mean_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "median_app_rating"] = high_review_median_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "75th_perc_app_rating"] = high_review_p75_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "max_app_rating"] = high_review_max_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "variability_in_middle_50perc_rating"] = high_review_iqr_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "average_spread_from_mean_rating"] = high_review_std_rating
        high_review_rating_stats_by_category_df.loc[cat_selected, "has_high_review_data"] = True

    print("High_review_rating_stats_by_category:\n", high_review_rating_stats_by_category_df.head())
    high_review_rating_stats_by_category_df.to_csv(OUT_HIGH_REVIEW_RATING_STATS_BY_CAT_CSV, index = False)

    rating_bins_by_category_df = num_of_apps_per_category.copy()

    for cat in base_rating_stats_by_category_df["category"]:
        if pd.isna(cat):
            base_ratings = df.loc[df["category"].isna(), "rating"].dropna()
            cat_selected = base_rating_stats_by_category_df["category"].isna()
        else:
            base_ratings = df.loc[df["category"] == cat, "rating"].dropna()
            cat_selected = base_rating_stats_by_category_df["category"] == cat

        
        binned_ratings = pd.cut(
            base_ratings,
            bins = RATING_BINS,
            labels = RATING_BINS_LABELS,
            right = False,
            include_lowest = True
        )
        count_by_bin = binned_ratings.value_counts().reindex(RATING_BINS_LABELS, fill_value = 0)
        perc_by_bin = (count_by_bin / len(base_ratings) * 100).round(2)

        for rating_bin in RATING_BINS_LABELS:
            rating_bins_by_category_df.loc[cat_selected, f"num_apps_{rating_bin}"] = int(count_by_bin[rating_bin])
            rating_bins_by_category_df.loc[cat_selected, f"percentage_{rating_bin}"] = float(perc_by_bin[rating_bin])

    print("Rating bins by category:\n", rating_bins_by_category_df.head()) 
    rating_bins_by_category_df.to_csv(OUT_RATING_BUCKET_APP_COUNT_BY_CAT_CSV, index = False)

    rating_quantiles_by_category_df = num_of_apps_per_category.copy()
    for cat in rating_quantiles_by_category_df["category"]:
        if pd.isna(cat):
            base_ratings = df.loc[df["category"].isna(), "rating"].dropna()
            cat_selected = base_rating_stats_by_category_df["category"].isna()
        else:
            base_ratings = df.loc[df["category"] == cat, "rating"].dropna()
            cat_selected = base_rating_stats_by_category_df["category"] == cat

        qcats = pd.qcut(base_ratings, q = 4, duplicates = "drop")
        ordered_intervals = qcats.cat.categories  
        labels_in_order = [f"Q{i+1}" for i in range(len(ordered_intervals))]
        qcats_labeled = qcats.cat.rename_categories(labels_in_order)

        counts_by_quartile = (
        qcats_labeled.value_counts()
        .reindex(labels_in_order, fill_value = 0)
    )
        perc_by_quartile = (counts_by_quartile / int(len(base_ratings)) * 100).round(2)

        rating_quantiles_by_category_df.loc[cat_selected, "num_apps_Q1"] = int(counts_by_quartile["Q1"])
        rating_quantiles_by_category_df.loc[cat_selected, "num_apps_Q2"] = int(counts_by_quartile["Q2"])
        rating_quantiles_by_category_df.loc[cat_selected, "num_apps_Q3"] = int(counts_by_quartile["Q3"])
        rating_quantiles_by_category_df.loc[cat_selected, "num_apps_Q4"] = int(counts_by_quartile["Q4"])

        rating_quantiles_by_category_df.loc[cat_selected, "percentage_Q1"] = float(perc_by_quartile["Q1"])
        rating_quantiles_by_category_df.loc[cat_selected, "percentage_Q2"] = float(perc_by_quartile["Q2"])
        rating_quantiles_by_category_df.loc[cat_selected, "percentage_Q3"] = float(perc_by_quartile["Q3"])
        rating_quantiles_by_category_df.loc[cat_selected, "percentage_Q4"] = float(perc_by_quartile["Q4"])

        for label, interval in zip(labels_in_order, qcats.cat.categories):
            rating_quantiles_by_category_df.loc[cat_selected, f"{label}_interval"] = str(interval)

    print("Rating quantile buckets by category:\n", rating_quantiles_by_category_df.head())
    rating_quantiles_by_category_df.to_csv(OUT_RATING_QUANTILE_BUCKETS_BY_CAT_CSV, index = False)


    if 'last_updated' not in df.columns:
        raise SystemExit("last_updated column required for next steps")
    
    
    last_updated = df['last_updated']
    last_updated = pd.to_datetime(last_updated, errors = "coerce")
    TODAY = last_updated.max() + pd.Timedelta(days = 1)

    days_since_last_update = (TODAY - last_updated).dt.days

    missing_dates_count = days_since_last_update.isna().sum()
    negative_days_count = (days_since_last_update < 0).sum()

    if missing_dates_count > 0:
        print(f"Missing last_updated rows: {missing_dates_count}")
    if negative_days_count > 0:
        print(f"last_updated after {TODAY.date()}: {negative_days_count}")

    put_days_since_last_update_of_apps_in_bins = pd.cut(
        days_since_last_update,
        bins = LAST_UPDATE_DATE_BINS,
        labels = LAST_UPDATE_DATE_BINS_LABEL,
        right = False,
        include_lowest = True
    )
    
    put_days_since_last_update_of_apps_in_bins = put_days_since_last_update_of_apps_in_bins.cat.add_categories(["Missing"]).fillna("Missing")

    num_apps_in_days_since_last_update_bins = put_days_since_last_update_of_apps_in_bins.value_counts()
    perc_apps_in_days_since_last_update_bins = (num_apps_in_days_since_last_update_bins / len(put_days_since_last_update_of_apps_in_bins)) * 100

    put_days_since_last_update_of_apps_in_bins_df = (
        num_apps_in_days_since_last_update_bins.rename_axis("days_bucket")
        .reset_index(name = "num_of_apps")
        .merge(
            perc_apps_in_days_since_last_update_bins.rename_axis("days_bucket").reset_index(name = "percentage"),
            on = "days_bucket",
            how = "left"
        ).sort_values("days_bucket", key = lambda s : s.map({"0-90d" : 0,"91-180d" : 1,"181-365d" : 2,">365d" : 3,"Missing" : 4}))
    )

    put_days_since_last_update_of_apps_in_bins_df.to_csv(OUT_RECENCY_UPDATE_OVERALL, index = False)
    print("Number and percentage of apps per number of days they were last updated: \n", put_days_since_last_update_of_apps_in_bins_df.head())

    days_since_last_update_for_cat_df = pd.DataFrame({
        "category" : df['category'],
        "days_since_last_update" : days_since_last_update
    })

    days_since_last_update_for_cat_df["app_is_from_0-90d"] = days_since_last_update_for_cat_df['days_since_last_update'].le(90).fillna(False)

    last_update_num_of_apps_per_cat = days_since_last_update_for_cat_df["category"].value_counts(dropna = False)

    last_update_num_of_apps_per_cat_df = (
        last_update_num_of_apps_per_cat.rename_axis("category")
        .reset_index(name = "num_apps")             
    ) 

    for cat in last_update_num_of_apps_per_cat_df['category']:
        if pd.isna(cat):
            num_days_since_last_update_by_cat = days_since_last_update_for_cat_df.loc[days_since_last_update_for_cat_df['category'].isna(), ['days_since_last_update', 'app_is_from_0-90d']]
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'].isna(), 'num_of_apps_is_0-90d'] = num_days_since_last_update_by_cat['app_is_from_0-90d'].sum()
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'].isna(), 'percent_of_app_is_0-90d'] = (num_days_since_last_update_by_cat["app_is_from_0-90d"].mean()) * 100
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'].isna(), 'median_days_of_last_update'] = num_days_since_last_update_by_cat["days_since_last_update"].median()
        else:
            num_days_since_last_update_by_cat = days_since_last_update_for_cat_df.loc[days_since_last_update_for_cat_df['category'] == cat, ['days_since_last_update', 'app_is_from_0-90d']]
        
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'] == cat, 'num_of_apps_is_0-90d'] = num_days_since_last_update_by_cat['app_is_from_0-90d'].sum()
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'] == cat, 'percent_of_app_is_0-90d'] = (num_days_since_last_update_by_cat["app_is_from_0-90d"].mean()) * 100
            last_update_num_of_apps_per_cat_df.loc[last_update_num_of_apps_per_cat_df['category'] == cat, 'median_days_of_last_update'] = num_days_since_last_update_by_cat["days_since_last_update"].median()

    last_update_num_of_apps_per_cat_df = last_update_num_of_apps_per_cat_df.sort_values(['num_of_apps_is_0-90d', 'num_apps'], ascending=[False, False], kind = 'stable')
    print("Number and percentage of apps that were updated 0-90 days ago per category: \n",last_update_num_of_apps_per_cat_df)
    last_update_num_of_apps_per_cat_df.to_csv(OUT_RECENCY_UPDATE_BY_CATEGORY, index = False)

    valid_dates = last_updated.dropna()
    p25 = valid_dates.quantile(0.25)
    med = valid_dates.quantile(0.50)
    p75 = valid_dates.quantile(0.75)
    last_updated_stats_df = pd.DataFrame([{
        "min_date" : valid_dates.min().date().isoformat(),
        "p25_date" : p25.date().isoformat(),
        "median_date" : med.date().isoformat(),
        "p75_date" : p75.date().isoformat(),
        "max_date" : valid_dates.max().date().isoformat(),
        "missing_count" : int(missing_dates_count)
    }])

    print("Stats of last updated app dates: \n",last_updated_stats_df)
    last_updated_stats_df.to_csv(OUT_LAST_UPDATED_STATS_CSV, index = False)

if __name__ == "__main__":
    main()
