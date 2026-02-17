import re
import pandas as pd

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

def correct_time_axis(df: pd.DataFrame):
    """
    If the first column looks like consecutive years AND there are exactly 12 rows,
    we assume the chart is monthly and replace the time axis with Jan–Dec.

    Handles values like: 2000, 2000.0, "Year 2000", etc.
    Returns: (df_corrected, corrected_flag)
    """
    time_col = df.columns[0]

    raw_vals = df[time_col].astype(str).str.strip().tolist()

    years = []
    for v in raw_vals:
        m = re.search(r"(19|20)\d{2}", v)
        if m:
            years.append(int(m.group(0)))

    # Must have extracted years for most rows to trust this heuristic
    if len(years) >= max(8, len(df) - 2):
        years_sorted = sorted(years)
        is_consecutive = all(
            years_sorted[i] + 1 == years_sorted[i + 1]
            for i in range(len(years_sorted) - 1)
        )

        # Key heuristic: 12 consecutive "years" => likely months
        if is_consecutive and len(df) == 12:
            df = df.copy()
            df[time_col] = MONTH_ORDER
            return df, True

    return df, False


def analyze_revenue_trend(df: pd.DataFrame):
    """
    Basic time-series analytics:
      - auto-correct time axis if model likely hallucinated years for monthly charts
      - compute Growth_% (period-over-period % change)
      - detect overall trend, peak, and lowest points

    Assumes:
      - first column is time-like
      - second column is numeric value (revenue)
    """
    if df.shape[1] < 2:
        raise ValueError("DataFrame must have at least 2 columns (time, value).")

    # 1) Correct time axis (months fix)
    df, corrected = correct_time_axis(df)

    time_col = df.columns[0]
    value_col = df.columns[1]

    # 2) Sort if time is numeric (e.g., Year). For months we keep current order.
    if pd.api.types.is_numeric_dtype(df[time_col]):
        df = df.sort_values(by=time_col)

    df = df.copy()

    # 3) Growth %
    df["Growth_%"] = df[value_col].pct_change() * 100
    df["Growth_%"] = df["Growth_%"].fillna(0)

    # 4) Overall trend
    start_value = float(df[value_col].iloc[0])
    end_value = float(df[value_col].iloc[-1])

    if end_value > start_value:
        trend = "Increasing"
    elif end_value < start_value:
        trend = "Decreasing"
    else:
        trend = "Stable"

    # 5) Peak and lowest
    peak_row = df.loc[df[value_col].idxmax()]
    low_row = df.loc[df[value_col].idxmin()]

    insights = {
        "trend": trend,
        "start_value": start_value,
        "end_value": end_value,
        "peak_period": peak_row[time_col],
        "peak_value": float(peak_row[value_col]),
        "lowest_period": low_row[time_col],
        "lowest_value": float(low_row[value_col]),
        "time_corrected": corrected,
        "time_col": time_col,
        "value_col": value_col,
    }

    return df, insights
def detect_anomalies(df: pd.DataFrame, value_col: str, z_thresh: float = 2.0):
    df = df.copy()
    if "Growth_%" not in df.columns:
        df["Growth_%"] = df[value_col].pct_change() * 100
        df["Growth_%"] = df["Growth_%"].fillna(0)
    mean_g = df["Growth_%"].mean()
    std_g = df["Growth_%"].std()
    if std_g == 0 or pd.isna(std_g):
        df["Growth_Z"] = 0.0
        df["Anomaly"] = False
        df["Anomaly_Type"] = ""
        return df
    df["Growth_Z"] = (df["Growth_%"] - mean_g) / std_g
    df["Anomaly"] = df["Growth_Z"].abs() > z_thresh
    def label(z):
        if z >= z_thresh:
            return "Spike"
        if z <= -z_thresh:
            return "Drop"
        return ""
    df["Anomaly_Type"] = df["Growth_Z"].apply(label)
    return df
            
    

