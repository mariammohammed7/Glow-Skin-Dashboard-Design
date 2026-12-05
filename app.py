"""Glow Skin retail business intelligence dashboard."""

import calendar
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request


BASE = Path(__file__).parent
DB = BASE / "database" / "glow_skin.db"
app = Flask(__name__)


def query(sql, args=()):
    """Run a read-only query and return rows as dictionaries."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in con.execute(sql, args).fetchall()]
    finally:
        con.close()


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/options")
def options():
    """Return values used to populate the dashboard filters."""
    return jsonify(
        branches=query(
            "SELECT branch_id id, branch_name name FROM branches"
        ),
        products=query(
            "SELECT product_id id, product_name name FROM products"
        ),
        categories=query(
            "SELECT DISTINCT category name FROM products ORDER BY name"
        ),
        brands=query(
            "SELECT DISTINCT brand name FROM products ORDER BY name"
        ),
        employees=query(
            """
            SELECT employee_id id, full_name name
            FROM employees
            WHERE job_title LIKE '%Consultant%'
            ORDER BY name
            """
        ),
    )


@app.get("/api/dashboard")
def dashboard():
    """Return filtered KPIs and chart data from SQLite."""
    filters = request.args
    where = ["1=1"]
    args = []

    filter_columns = [
        ("s.branch_id", "branch"),
        ("s.product_id", "product"),
        ("p.category", "category"),
        ("p.brand", "brand"),
        ("s.employee_id", "employee"),
    ]

    for column, key in filter_columns:
        if filters.get(key):
            where.append(f"{column}=?")
            args.append(filters[key])

    year = filters.get("year", "2026")
    where.append('strftime("%Y", s.sale_date)=?')
    args.append(year)

    if filters.get("start"):
        where.append("s.sale_date>=?")
        args.append(filters["start"])
    if filters.get("end"):
        where.append("s.sale_date<=?")
        args.append(filters["end"])

    sales_filter = " AND ".join(where)
    metric = filters.get("metric", "revenue")
    metric_field = {
        "revenue": "total_revenue",
        "quantity": "quantity_sold",
        "profit": "profit",
    }.get(metric, "total_revenue")
    sort_alias = {
        "revenue": "revenue",
        "quantity": "units",
        "profit": "profit",
    }.get(metric, "revenue")

    totals = query(
        f"""
        SELECT
            COALESCE(SUM(s.total_revenue), 0) revenue,
            COALESCE(SUM(s.profit), 0) profit,
            COUNT(*) transactions,
            COALESCE(SUM(s.quantity_sold), 0) units,
            COUNT(DISTINCT s.branch_id) active_branches,
            COALESCE(AVG(s.total_revenue), 0) avg_transaction
        FROM sales s
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        """,
        args,
    )[0]

    # Expenses follow the selected branch, year, and date range.
    expense_where = ['strftime("%Y", expense_date)=?']
    expense_args = [year]

    if filters.get("branch"):
        expense_where.append("branch_id=?")
        expense_args.append(filters["branch"])
    if filters.get("start"):
        expense_where.append("expense_date>=?")
        expense_args.append(filters["start"])
    if filters.get("end"):
        expense_where.append("expense_date<=?")
        expense_args.append(filters["end"])

    expense_filter = " AND ".join(expense_where)
    expense_total = query(
        "SELECT COALESCE(SUM(amount), 0) value "
        f"FROM expenses WHERE {expense_filter}",
        expense_args,
    )[0]["value"]
    totals["expenses"] = expense_total

    totals["best_product"] = query(
        f"""
        SELECT p.product_name name
        FROM sales s
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        GROUP BY s.product_id
        ORDER BY SUM(s.quantity_sold) DESC
        LIMIT 1
        """,
        args,
    )

    monthly = query(
        f"""
        SELECT strftime('%m', s.sale_date) month_number,
               SUM(s.{metric_field}) value
        FROM sales s
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        GROUP BY month_number
        ORDER BY month_number
        """,
        args,
    )
    for row in monthly:
        month_number = int(row.pop("month_number"))
        row["month"] = calendar.month_name[month_number][:3]

    branches = query(
        f"""
        SELECT b.branch_id id,
               b.branch_name name,
               b.city,
               SUM(s.total_revenue) revenue,
               SUM(s.profit) profit,
               SUM(s.quantity_sold) units,
               COUNT(*) transactions
        FROM sales s
        JOIN branches b USING(branch_id)
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        GROUP BY b.branch_id
        ORDER BY {sort_alias} DESC
        """,
        args,
    )

    categories = query(
        f"""
        SELECT p.category name,
               SUM(s.total_revenue) revenue,
               SUM(s.profit) profit,
               SUM(s.quantity_sold) units
        FROM sales s
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        GROUP BY p.category
        ORDER BY {sort_alias} DESC
        """,
        args,
    )

    products = query(
        f"""
        SELECT p.product_id id,
               p.product_name name,
               p.category,
               SUM(s.quantity_sold) units,
               SUM(s.total_revenue) revenue,
               SUM(s.profit) profit,
               MAX(s.unit_price) price
        FROM sales s
        JOIN products p USING(product_id)
        WHERE {sales_filter}
        GROUP BY p.product_id
        ORDER BY {sort_alias} DESC
        LIMIT 5
        """,
        args,
    )

    inventory = query(
        """
        SELECT p.product_name name,
               i.available_stock stock,
               i.minimum_stock_level minimum,
               i.inventory_status status
        FROM inventory i
        JOIN products p USING(product_id)
        WHERE (?='' OR i.branch_id=?)
        ORDER BY (i.available_stock * 1.0 / i.minimum_stock_level) ASC
        LIMIT 12
        """,
        (filters.get("branch", ""), filters.get("branch", "")),
    )

    branch_expenses = query(
        """
        SELECT b.branch_name name, SUM(e.amount) expenses
        FROM expenses e
        JOIN branches b USING(branch_id)
        WHERE strftime("%Y", e.expense_date)=?
        GROUP BY e.branch_id
        """,
        (year,),
    )
    expense_by_branch = {
        row["name"]: row["expenses"] for row in branch_expenses
    }

    for branch in branches:
        branch["expenses"] = expense_by_branch.get(branch["name"], 0)
        branch["margin"] = (
            round(branch["profit"] / branch["revenue"] * 100, 1)
            if branch["revenue"]
            else 0
        )

    return jsonify(
        kpis=totals,
        monthly=monthly,
        branches=branches,
        categories=categories,
        products=products,
        inventory=inventory,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
