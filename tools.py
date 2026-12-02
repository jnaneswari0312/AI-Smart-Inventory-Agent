
import pandas as pd

def analyze_inventory():
    df = pd.read_csv("inventory.csv")

    results = []

    for _, row in df.iterrows():
        days_left = row["stock"] / row["sales_per_day"]

        reorder_qty = max(
            0,
            (row["sales_per_day"] * row["lead_time"] + row["reorder_level"]) - row["stock"]
        )

        if days_left <= row["lead_time"]:
            status = "STOCK OUT RISK"
        elif row["stock"] <= row["reorder_level"]:
            status = "LOW STOCK"
        else:
            status = "HEALTHY"

        results.append({
            "Product": row["product_name"],
            "Current Stock": int(row["stock"]),
            "Days Until Stockout": round(days_left, 1),
            "Status": status,
            "Recommended Reorder": int(reorder_qty)
        })

    return pd.DataFrame(results)
