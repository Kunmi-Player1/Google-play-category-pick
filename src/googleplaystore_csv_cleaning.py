import numpy as np
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

RAW_CSV = RAW_DIR/ "googleplaystore.csv"
PROCESSED_CSV = PROCESSED_DIR/ "googleplaystore_cleaning.csv" 
POST_CLEAN_SUMMARY_CSV = PROCESSED_DIR / "post_clean_result.csv"

EXPECTED_COLUMNS = [
    "app", "category", "rating", "reviews", "size", "installs",
    "type", "price", "content_rating", "genres",
    "last_updated", "current_ver", "android_ver",
]

BAD_APP_NAME = "Life Made WI-Fi Touchscreen Photo Frame"

def main():
    if not RAW_CSV.exists():
        raise SystemExit(f"Csv not found in {RAW_DIR}, Download googleplay store data from kaggle")
    
    PROCESSED_DIR.mkdir(parents = True, exist_ok = True)

    df = pd.read_csv(RAW_CSV, low_memory = False, encoding_errors = "ignore")

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-z]+", "_", regex = True)
        .str.strip("_")
    )

    print("Num of rows and cols:\n ", df.shape)
    print("Top 10 rows:\n ", df.head(10))
    print("Last ten rows:\n ", df.tail(10))
    print("Data set columns and dtypes:\n", df.info())

    missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]

    if missing_cols:
        print(f"Missing expected columns {missing_cols}")
        df = df.reindex(columns = EXPECTED_COLUMNS)
    else:
        df = df[EXPECTED_COLUMNS]


    df["app"] = df["app"].astype(str).str.strip().str.lower()

    df['reviews'] = pd.to_numeric(df['reviews'], errors='coerce')
    df['last_updated'] = pd.to_datetime(df['last_updated'], errors='coerce')

    df = (
        df.sort_values(["app", "reviews", "last_updated"], ascending = [True, False, False])
          .drop_duplicates(subset = ["app"], keep = "first")
          .reset_index(drop = True)
    )

    bad_app_name_rows = df['app'].astype(str).str.strip().str.lower().eq(BAD_APP_NAME.lower())
    bad_app_name_rows_count = int(bad_app_name_rows.sum())
    if bad_app_name_rows_count > 0:
        df = df.loc[~bad_app_name_rows]
        print(f"Number of rows removed due to bad app name(App = {BAD_APP_NAME}) = {bad_app_name_rows_count}")

    df['rating'] = pd.to_numeric(df['rating'], errors = 'coerce')
    bad_rating_rows = ((df['rating'] < 1) | (df['rating'] > 5))
    bad_rating_rows_count = int(bad_rating_rows.sum())
    if bad_rating_rows_count > 0:
        df.loc[bad_rating_rows, 'rating'] = np.nan
        print(f"Total number of rating rows turned into nan(if 1 > rating > 5) = {bad_rating_rows_count}")

    df['reviews'] = pd.to_numeric(df['reviews'], errors = 'coerce')

    bad_installs_rows = df['installs'].astype(str).str.strip().str.lower().str.contains(r'[+,]', regex = True, na = False)
    bad_installs_rows_count = int(bad_installs_rows.sum())
    if bad_installs_rows_count > 0:
        df['installs'] = (
            df['installs'].astype(str).str.strip().str.lower().replace(r'[+,]', "", regex = True)
            .pipe(pd.to_numeric, errors = 'coerce')
        )
        print(f"Total number of installs rows fixed(basically making the rows int) = {bad_installs_rows_count}")

    else:
        df['installs'] = pd.to_numeric(df["installs"], errors = "coerce")

    neg_installs = df['installs'] < 0
    neg_installs_rows_count = int(neg_installs.sum())
    if neg_installs_rows_count > 0:
        df.loc[neg_installs, 'installs'] = np.nan
        print(f"Number of negative installs = {neg_installs_rows_count}")

    bad_price_rows = df['price'].astype(str).str.strip().str.lower().str.contains(r'[$]', regex = True, na = False)
    bad_price_rows_count = int(bad_price_rows.sum())
    if bad_price_rows_count > 0:
        df['price'] = (
            df['price'].astype(str).str.strip().str.lower().replace(r'[$]', "", regex = True)
            .pipe(pd.to_numeric, errors = "coerce")
        )
        print(f"Total number of price rows fixed(basically just removing the $ sign) = {bad_price_rows_count}")
    else:
        df['price'] = pd.to_numeric(df['price'], errors = "coerce")
        
    neg_price_rows = df['price'] < 0
    neg_price_rows_count = int(neg_price_rows.sum())
    if neg_price_rows_count > 0:
        df.loc[neg_price_rows, 'price'] = np.nan
        print(f"Number of negative price rows turned to nan = {neg_price_rows_count}")
    
    size_rows_without_string = pd.Series(np.nan, index = df.index, dtype = "object")

    bad_size_rows_with_string = df['size'].astype(str).str.strip().str.lower().isin(['varies with device', ''])
    bad_size_rows_with_string_count = int(bad_size_rows_with_string.sum())

    if bad_size_rows_with_string_count > 0:
        size_rows_without_string.loc[~bad_size_rows_with_string] = df.loc[~bad_size_rows_with_string, 'size']
        print(f"Number of size rows with string text or empty ('varies with device', '') removed from new column is = {bad_size_rows_with_string_count}")
    else:
        size_rows_without_string = df['size'].astype("object")

    size_text_form = size_rows_without_string.astype(str).str.strip().str.lower()
    bad_size_rows_with_m = size_text_form.str.contains(r"[m]", regex = True, na = False)
    bad_size_rows_with_m_count = int(bad_size_rows_with_m.sum())
    if bad_size_rows_with_m_count > 0:
        size_rows_without_string.loc[bad_size_rows_with_m] = (
            size_text_form.loc[bad_size_rows_with_m].str.replace(r"[m]", "", regex = True)
            .pipe(pd.to_numeric, errors = "coerce")
        )
        print(f"Number of size rows with m(megabyte) that were edited to remove the m = {bad_size_rows_with_m_count}")

    bad_size_rows_with_k = size_text_form.str.contains(r"[k]", regex = True, na = False)
    bad_size_rows_with_k_count = int(bad_size_rows_with_k.sum())
    if bad_size_rows_with_k_count > 0:
        size_rows_without_string.loc[bad_size_rows_with_k] = (
            size_text_form.loc[bad_size_rows_with_k].str.replace(r"[k]", "", regex = True)
            .pipe(pd.to_numeric, errors = "coerce")
        ) / 1024.0
        print(f"number of size rows witk k(kilobyte) that were edited to remove k and convert to mb = {bad_size_rows_with_k_count}")

    size_rows_without_string = pd.to_numeric(size_rows_without_string, errors = "coerce")
    df['size_mb'] = size_rows_without_string

    bad_size_mb_rows_neg = df['size_mb'] < 0
    bad_size_mb_rows_neg_count = int(bad_size_mb_rows_neg.sum())
    if bad_size_mb_rows_neg_count > 0:
        df.loc[bad_size_mb_rows_neg, 'size_mb'] = np.nan
        print(f"Number of negative rows removed from size_mb column = {bad_size_mb_rows_neg_count}")

    df['last_updated'] = pd.to_datetime(df['last_updated'], errors = "coerce")

    for col in ["category", "content_rating", "genres", "type"]:
        if col in df.columns:
            df[col] = df[col].astype("category")

    cleaning_result_numbers = {
    "rows_total_after_cleaning" : len(df),
    "null_rating" : df["rating"].isna().sum(),
    "null_reviews" : df["reviews"].isna().sum(),
    "null_installs" : df["installs"].isna().sum(),
    "null_price" : df["price"].isna().sum(),
    "null_size_mb" : df["size_mb"].isna().sum(),
    "null_last_updated" : df["last_updated"].isna().sum(),
    "negative_price" : neg_price_rows_count,
    "negative_size_mb" : bad_size_mb_rows_neg_count,
    "ratings_outside_[1,5]_remaining" : bad_rating_rows_count
    }

    post_cleaning_result_df = pd.DataFrame(list(cleaning_result_numbers.items()), columns = ["metric", "count"])
    post_cleaning_result_df.to_csv(POST_CLEAN_SUMMARY_CSV, index=False)

    print("Numeric columns stats:\n ")
    print(df.select_dtypes(include = "number").describe())

    print("Catagorical column stats:\n ")
    print(df.select_dtypes(include = "category").describe())

    print("Date time stats: \n")
    print(df.select_dtypes(include = 'datetime64[ns]').describe())

    df.to_csv(PROCESSED_CSV, index = False)
if __name__ == "__main__":
    main()



