import re
import pandas as pd

def _to_number(x: str):
    """
    Try to convert a string to a float.
    Handles commas, currency signs, percent signs, and extra text.
    Returns None if conversion is not possible.
    """
    x = str(x).strip()
    x = x.replace(",", "")
    # keep digits, dot, minus
    x = re.sub(r"[^0-9\.\-]", "", x)

    if x in ("", "-", "."):
        return None

    try:
        return float(x)
    except:
        return None


def parse_table_text(table_text: str) -> pd.DataFrame:
    """
    Robust parser for DePlot-like outputs.

    Handles:
      - <0x0A> tokens (encoded newline)
      - inconsistent row lengths (pads/truncates to match)
      - drops TITLE noise rows
      - best-effort numeric conversion

    Returns:
      pandas DataFrame
    """
    # 1) Normalize DePlot newline token
    text = table_text.replace("<0x0A>", "\n").strip()

    # 2) Keep only lines that look like table rows (contain '|')
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    lines = [ln for ln in lines if "|" in ln]

    # 3) Remove obvious noise lines like TITLE | ...
    cleaned = []
    for ln in lines:
        if ln.strip().upper().startswith("TITLE"):
            continue
        cleaned.append(ln)

    if len(cleaned) < 2:
        raise ValueError(
            "No usable table rows found. Model output did not contain a proper table."
        )

    # 4) Split each row by '|', trim whitespace
    rows = [[cell.strip() for cell in ln.split("|")] for ln in cleaned]

    # Remove empty cells caused by leading/trailing pipes
    rows = [[cell for cell in row if cell != ""] for row in rows]

    # 5) Determine the most common row length (mode)
    lengths = [len(r) for r in rows]
    target_len = max(set(lengths), key=lengths.count)

    # 6) Filter out rows that are way off (likely junk)
    filtered = [r for r in rows if abs(len(r) - target_len) <= 1]
    if len(filtered) < 2:
        raise ValueError("Table rows are too inconsistent to parse reliably.")

    # 7) Fix row lengths by padding/truncating
    fixed = []
    for r in filtered:
        if len(r) < target_len:
            r = r + [""] * (target_len - len(r))
        elif len(r) > target_len:
            r = r[:target_len]
        fixed.append(r)

    header = fixed[0]
    data = fixed[1:]

    df = pd.DataFrame(data, columns=header)

    # 8) Best-effort numeric conversion:
    # If most values in a column look numeric, keep that column numeric
    for col in df.columns:
        nums = df[col].apply(_to_number)
        if nums.notna().sum() >= max(2, int(0.6 * len(df))):
            df[col] = nums

    return df
