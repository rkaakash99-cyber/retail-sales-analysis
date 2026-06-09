from collections import defaultdict
from csv import DictReader
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "retail_sales.csv"
VISUALS_DIR = PROJECT_ROOT / "visuals"
REPORT_PATH = PROJECT_ROOT / "summary_report.md"


def money(value):
    return f"${value:,.2f}"


def add_metric(grouped, key, amount):
    grouped[key] += amount


def read_sales_data():
    rows = []
    with DATA_PATH.open(newline="", encoding="utf-8") as csv_file:
        for row in DictReader(csv_file):
            row["quantity"] = int(row["quantity"])
            row["unit_price"] = float(row["unit_price"])
            row["revenue"] = row["quantity"] * row["unit_price"]
            row["order_month"] = datetime.strptime(row["order_date"], "%Y-%m-%d").strftime("%Y-%m")
            rows.append(row)
    return rows


def write_bar_chart(data, title, output_path):
    width = 900
    height = 520
    margin_left = 110
    margin_right = 40
    margin_top = 70
    margin_bottom = 120
    chart_width = width - margin_left - margin_right
    chart_height = height - margin_top - margin_bottom
    max_value = max(data.values()) if data else 1
    bar_gap = 14
    bar_width = max(18, (chart_width - bar_gap * (len(data) - 1)) / len(data))
    colors = ["#2F6F73", "#8A5A44", "#4F6D7A", "#7D6B91", "#5B8E7D", "#C17C74"]

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{width / 2}" y="34" text-anchor="middle" font-family="Arial" font-size="24" font-weight="700" fill="#1f2933">{title}</text>',
        f'<line x1="{margin_left}" y1="{margin_top + chart_height}" x2="{width - margin_right}" y2="{margin_top + chart_height}" stroke="#b8c2cc"/>',
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + chart_height}" stroke="#b8c2cc"/>',
    ]

    for index, (label, value) in enumerate(data.items()):
        x = margin_left + index * (bar_width + bar_gap)
        bar_height = (value / max_value) * chart_height
        y = margin_top + chart_height - bar_height
        color = colors[index % len(colors)]
        label_x = x + bar_width / 2
        svg.extend(
            [
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_width:.2f}" height="{bar_height:.2f}" rx="4" fill="{color}"/>',
                f'<text x="{label_x:.2f}" y="{y - 8:.2f}" text-anchor="middle" font-family="Arial" font-size="13" fill="#1f2933">{money(value)}</text>',
                f'<text x="{label_x:.2f}" y="{margin_top + chart_height + 28}" text-anchor="end" transform="rotate(-35 {label_x:.2f},{margin_top + chart_height + 28})" font-family="Arial" font-size="13" fill="#374151">{label}</text>',
            ]
        )

    svg.append("</svg>")
    output_path.write_text("\n".join(svg), encoding="utf-8")


def sort_dict_desc(grouped):
    return dict(sorted(grouped.items(), key=lambda item: item[1], reverse=True))


def main():
    VISUALS_DIR.mkdir(exist_ok=True)
    rows = read_sales_data()

    total_orders = len({row["order_id"] for row in rows})
    total_units = sum(row["quantity"] for row in rows)
    total_revenue = sum(row["revenue"] for row in rows)
    average_order_value = total_revenue / total_orders

    monthly_revenue = defaultdict(float)
    category_revenue = defaultdict(float)
    segment_revenue = defaultdict(float)
    region_revenue = defaultdict(float)
    payment_revenue = defaultdict(float)

    for row in rows:
        add_metric(monthly_revenue, row["order_month"], row["revenue"])
        add_metric(category_revenue, row["product_category"], row["revenue"])
        add_metric(segment_revenue, row["customer_segment"], row["revenue"])
        add_metric(region_revenue, row["region"], row["revenue"])
        add_metric(payment_revenue, row["payment_method"], row["revenue"])

    monthly_revenue = dict(sorted(monthly_revenue.items()))
    category_revenue = sort_dict_desc(category_revenue)
    segment_revenue = sort_dict_desc(segment_revenue)
    region_revenue = sort_dict_desc(region_revenue)
    payment_revenue = sort_dict_desc(payment_revenue)

    write_bar_chart(monthly_revenue, "Monthly Revenue Trend", VISUALS_DIR / "monthly_revenue.svg")
    write_bar_chart(category_revenue, "Revenue by Product Category", VISUALS_DIR / "revenue_by_category.svg")
    write_bar_chart(segment_revenue, "Revenue by Customer Segment", VISUALS_DIR / "revenue_by_segment.svg")

    best_month = max(monthly_revenue, key=monthly_revenue.get)
    top_category = next(iter(category_revenue))
    top_segment = next(iter(segment_revenue))
    top_region = next(iter(region_revenue))
    top_payment = next(iter(payment_revenue))

    report = f"""# Retail Sales Performance Summary

## KPI Snapshot

| Metric | Value |
|---|---:|
| Total Orders | {total_orders} |
| Total Units Sold | {total_units} |
| Total Revenue | {money(total_revenue)} |
| Average Order Value | {money(average_order_value)} |

## Main Findings

- The highest revenue month was {best_month}, with {money(monthly_revenue[best_month])} in sales.
- {top_category} was the strongest product category, generating {money(category_revenue[top_category])}.
- {top_segment} customers contributed the highest revenue at {money(segment_revenue[top_segment])}.
- The top region was {top_region}, with {money(region_revenue[top_region])} in revenue.
- {top_payment} was the most valuable payment method by revenue.

## Revenue by Product Category

| Product Category | Revenue |
|---|---:|
"""

    for category, revenue in category_revenue.items():
        report += f"| {category} | {money(revenue)} |\n"

    report += "\n## Revenue by Customer Segment\n\n| Customer Segment | Revenue |\n|---|---:|\n"
    for segment, revenue in segment_revenue.items():
        report += f"| {segment} | {money(revenue)} |\n"

    report += "\n## Business Recommendations\n\n"
    report += "- Prioritize Electronics promotions because it is the highest-revenue category.\n"
    report += "- Create retention campaigns for Corporate customers because they show the strongest revenue contribution.\n"
    report += "- Investigate low-performing regions and categories to identify pricing, inventory, or marketing gaps.\n"
    report += "- Use monthly sales peaks to plan inventory and promotional campaigns more effectively.\n"

    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Analysis complete. Report saved to: {REPORT_PATH}")
    print(f"Visuals saved to: {VISUALS_DIR}")


if __name__ == "__main__":
    main()
