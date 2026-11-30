import pandas as pd


def load_table(path):
    path = str(path)
    if path.endswith(".numbers"):
        from numbers_parser import Document
        doc = Document(path)
        table = doc.sheets[0].tables[0]      # first sheet, first table
        rows = table.rows(values_only=True)
        df = pd.DataFrame(rows[1:], columns=rows[0])
    elif path.endswith(".xlsx"):
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)
    return df.dropna(how="all").reset_index(drop=True)


if __name__ == "__main__":
    import config
    df = load_table(config.INPUT_FILE)
    print(df.head())
    print("\nColumns:", list(df.columns))
    print("Rows with data:", len(df))