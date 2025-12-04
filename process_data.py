import pandas as pd
import numpy as np


def main(
    input_path: str = "source.csv",
    output_path: str = "result.csv",
):
    df = pd.read_csv(input_path)

    # 1) Datetime: UTC -> UTC+6
    df["Datetime"] = pd.to_datetime(df["Datetime"])
    df["Datetime"] = df["Datetime"] + pd.Timedelta(hours=6)

    # 2) Product A prices per timestamp
    # Name column: ProductA / ProductB
    df_A = (
        df[df["Name"] == "ProductA"][["Datetime", "Price"]]
        .rename(columns={"Price": "Price_A"})
        .drop_duplicates(subset="Datetime")
    )

    # Merge Product A price into all rows (for ProductB diff)
    df = df.merge(df_A, on="Datetime", how="left")

    # 3) Effective price logic
    effective = np.zeros(len(df))

    mask_A = df["Name"] == "ProductA"
    mask_B = df["Name"] == "ProductB"
    mask_impure = df["Purity"] == "Impure"

    # Product A: outright
    effective[mask_A] = df.loc[mask_A, "Price"]

    # Product B: diff = Price_B - matching ProductA price
    effective[mask_B] = df.loc[mask_B, "Price"] - df.loc[mask_B, "Price_A"]

    # Impure: reduce price to 3/4
    effective[mask_impure] *= 0.75

    # 4) Total = Amount * effective price
    df["total"] = df["Amount"] * effective

    # 5) Save
    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    main()