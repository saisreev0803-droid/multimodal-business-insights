import pandas as pd
def analyze_revenue_trend(df):
    time_col = df.columns[0]
    value_col = df.columns[1]
    df = df.sort_values(by=time_col)
    df["Growth_%"] = df[value_col].pct_change() * 100
    df["Growth_%"] = df["Growth_%"].fillna(0)
    start_value = df[value_col].iloc[0]
    end_value = df[value_col].iloc[-1]
    if end_value > start_value:
        trend = "Increasing"
    elif end_value < start_value:
        trend = "Decreasing"
    else:
        trend = "Stable"
    peak_row = df.loc[df[value_col].idxmax()]
    low_row = df.loc[df[value_col].idxmin()]
    insights = {
        "trend": trend,
        "start_value": start_value,
        "end_value": end_value,
        "peak_year": peak_row[time_col],
        "peak_value": peak_row[value_col],
        "lowest_year": low_row[time_col],
        "lowest_value": low_row[value_col]
    }
    return df, insights