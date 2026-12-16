import io
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def build_sales_report(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Process sales records using pandas and numpy to find best/lowest sellers and key stats."""
    if not records:
        return {
            "project": "Farsight: Fast Food Restaurant Sales Analytics",
            "total_records": 0,
            "total_units_sold": 0,
            "total_revenue": 0.0,
            "average_units_per_sale": 0.0,
            "average_revenue_per_sale": 0.0,
            "best_selling_product": None,
            "lowest_selling_product": None,
            "product_summary": [],
            "category_summary": [],
        }

    df = pd.DataFrame(records)
    df["quantity_sold"] = df["quantity_sold"].astype(int)
    df["unit_price"] = df["unit_price"].astype(float)
    df["revenue"] = df["quantity_sold"] * df["unit_price"]

    # Overall statistics using numpy
    total_units_sold = int(np.sum(df["quantity_sold"].to_numpy()))
    total_revenue = round(float(np.sum(df["revenue"].to_numpy())), 2)
    avg_units = round(float(np.mean(df["quantity_sold"].to_numpy())), 2)
    avg_revenue = round(float(np.mean(df["revenue"].to_numpy())), 2)

    # Group by product to identify best-selling and lowest-selling items
    product_df = (
        df.groupby("product_name", as_index=False)
        .agg(
            total_quantity_sold=("quantity_sold", "sum"),
            total_revenue=("revenue", "sum"),
            average_unit_price=("unit_price", "mean"),
        )
        .sort_values(by=["total_quantity_sold", "total_revenue"], ascending=[False, False])
        .reset_index(drop=True)
    )

    product_summary = [
        {
            "product_name": row["product_name"],
            "total_quantity_sold": int(row["total_quantity_sold"]),
            "total_revenue": round(float(row["total_revenue"]), 2),
            "average_unit_price": round(float(row["average_unit_price"]), 2),
        }
        for _, row in product_df.iterrows()
    ]

    best_selling = product_summary[0]
    lowest_selling = product_summary[-1]

    # Group by category
    category_df = (
        df.groupby("category", as_index=False)
        .agg(
            total_quantity_sold=("quantity_sold", "sum"),
            total_revenue=("revenue", "sum"),
        )
        .sort_values(by="total_quantity_sold", ascending=False)
        .reset_index(drop=True)
    )

    category_summary = [
        {
            "category": row["category"],
            "total_quantity_sold": int(row["total_quantity_sold"]),
            "total_revenue": round(float(row["total_revenue"]), 2),
        }
        for _, row in category_df.iterrows()
    ]

    return {
        "project": "Farsight: Fast Food Restaurant Sales Analytics",
        "total_records": int(len(df)),
        "total_units_sold": total_units_sold,
        "total_revenue": total_revenue,
        "average_units_per_sale": avg_units,
        "average_revenue_per_sale": avg_revenue,
        "best_selling_product": best_selling,
        "lowest_selling_product": lowest_selling,
        "product_summary": product_summary,
        "category_summary": category_summary,
    }


def generate_sales_chart(records: list[dict[str, Any]]) -> bytes:
    """Generate a seaborn bar chart highlighting best-selling and lowest-selling products."""
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(9, 5))

    if not records:
        ax.text(
            0.5,
            0.5,
            "No sales records available yet.",
            ha="center",
            va="center",
            fontsize=14,
        )
        ax.set_axis_off()
    else:
        df = pd.DataFrame(records)
        df["quantity_sold"] = df["quantity_sold"].astype(int)

        product_df = (
            df.groupby("product_name", as_index=False)["quantity_sold"]
            .sum()
            .sort_values(by="quantity_sold", ascending=False)
            .reset_index(drop=True)
        )

        # Color-code: Best Seller (green), Lowest Seller (red), Others (blue)
        colors = []
        max_qty = product_df["quantity_sold"].max()
        min_qty = product_df["quantity_sold"].min()
        for qty in product_df["quantity_sold"]:
            if qty == max_qty:
                colors.append("#2ecc71")  # Best-selling
            elif qty == min_qty:
                colors.append("#e74c3c")  # Lowest-selling
            else:
                colors.append("#3498db")  # Other items

        sns.barplot(
            data=product_df,
            x="product_name",
            y="quantity_sold",
            hue="product_name",
            palette=colors,
            legend=False,
            ax=ax,
        )

        ax.set_title(
            "Farsight: Fast Food Sales by Product (Green = Best, Red = Lowest)",
            fontsize=13,
            fontweight="bold",
            pad=12,
        )
        ax.set_xlabel("Product Name", fontsize=11)
        ax.set_ylabel("Total Quantity Sold", fontsize=11)
        plt.xticks(rotation=20, ha="right")

        # Add quantity labels above each bar
        for patch in ax.patches:
            height = patch.get_height()
            ax.annotate(
                f"{int(height)}",
                (patch.get_x() + patch.get_width() / 2.0, height),
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
                xytext=(0, 4),
                textcoords="offset points",
            )

    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150)
    plt.close(fig)
    buffer.seek(0)
    return buffer.getvalue()
