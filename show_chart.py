import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

import db


def main():
    records = db.get_all_sales()
    if not records:
        print("No sales records found in MySQL. Add records via the API first.")
        return

    df = pd.DataFrame(records)
    df["quantity_sold"] = df["quantity_sold"].astype(int)
    df["unit_price"] = df["unit_price"].astype(float)
    df["revenue"] = df["quantity_sold"] * df["unit_price"]

    product_df = (
        df.groupby("product_name", as_index=False)
        .agg(
            total_quantity_sold=("quantity_sold", "sum"),
            total_revenue=("revenue", "sum"),
        )
        .sort_values(by="total_quantity_sold", ascending=False)
        .reset_index(drop=True)
    )

    print("\nFARSIGHT: FAST FOOD SALES SUMMARY")
    print(product_df.to_string(index=False))
    print(f"\nTotal units sold: {int(np.sum(df['quantity_sold']))}")
    print(f"Total revenue: {float(np.sum(df['revenue'])):.2f}")
    print(f"Best-selling product: {product_df.iloc[0]['product_name']}")
    print(f"Lowest-selling product: {product_df.iloc[-1]['product_name']}")

    # Color-code: Best Seller (green), Lowest Seller (red), Others (blue)
    max_qty = product_df["total_quantity_sold"].max()
    min_qty = product_df["total_quantity_sold"].min()
    colors = []
    for qty in product_df["total_quantity_sold"]:
        if qty == max_qty:
            colors.append("#2ecc71")
        elif qty == min_qty:
            colors.append("#e74c3c")
        else:
            colors.append("#3498db")

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(9, 5))
    ax = sns.barplot(
        data=product_df,
        x="product_name",
        y="total_quantity_sold",
        hue="product_name",
        palette=colors,
        legend=False,
    )

    plt.title("Farsight: Fast Food Sales by Product (Green = Best, Red = Lowest)")
    plt.xlabel("Product Name")
    plt.ylabel("Total Quantity Sold")
    plt.xticks(rotation=20, ha="right")

    for patch in ax.patches:
        height = patch.get_height()
        ax.annotate(
            f"{int(height)}",
            (patch.get_x() + patch.get_width() / 2.0, height),
            ha="center",
            va="bottom",
            fontweight="bold",
            xytext=(0, 4),
            textcoords="offset points",
        )

    plt.tight_layout()
    plt.savefig("sales_chart.png")

    # Scatter plot: Unit Price vs Quantity Sold by Category
    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="unit_price",
        y="quantity_sold",
        hue="category",
        s=120,
    )
    plt.title("Farsight: Unit Price vs Quantity Sold by Category")
    plt.xlabel("Unit Price")
    plt.ylabel("Quantity Sold")
    plt.tight_layout()
    plt.savefig("sales_scatter.png")

    # Display both charts
    plt.show()


if __name__ == "__main__":
    main()
