import pandas as pd
def parse_table_text(table_text):
    clean_text = table_text.replace("<0x0A>", "\n").strip()
    lines = [line.strip() for line in clean_text.split("\n") if line.strip()]
    lines = [line for line in lines if "|" in line]
    lines = [line for line in lines if not line.upper().startswith("TITLE")]
    if len(lines) < 2:
        raise ValueError("Not enough table rows found after cleaning.")
    rows = [[cell.strip() for cell in line.split("|")] for line in lines]
    header = rows[0]
    data = rows[1:]
    df = pd.DataFrame(data, columns=header)
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="ignore")
    return df