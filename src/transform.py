import pandas as pd

def transform_records(records):
    """Clean, type, sort and audit records without fabricating weekend rates."""
    df = pd.DataFrame(records)
    required = {"date", "base", "quote", "rate"}
    missing_columns = required - set(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    df = df[list(required)].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["base"] = df["base"].astype("string").str.upper().str.strip()
    df["quote"] = df["quote"].astype("string").str.upper().str.strip()
    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")
    df = df.dropna(subset=["date", "base", "quote", "rate"])
    df = df[(df["rate"] > 0) & (df["base"] != df["quote"])]
    before = len(df)
    df = df.drop_duplicates(subset=["date", "base", "quote"], keep="last")
    removed = before - len(df)
    df = df.sort_values(["date", "quote"]).reset_index(drop=True)

    # A gap report is diagnostic only. Weekends and ECB holidays are not errors.
    expected_days = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    observed_days = pd.DatetimeIndex(df["date"].drop_duplicates())
    missing_calendar_days = len(expected_days.difference(observed_days))
    print(f"Removed {removed} duplicate row(s).")
    print(f"Calendar dates without observations: {missing_calendar_days} "
          "(expected on weekends/holidays; values are not imputed).")
    print(f"Clean dataset: {len(df):,} rows, {df['date'].nunique():,} observation dates.")
    return df
