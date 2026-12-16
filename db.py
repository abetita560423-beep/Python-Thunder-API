import os
from datetime import date
from typing import Any, Optional

import mysql.connector
from mysql.connector import Error


def get_connection():
    """Create and return a new MySQL database connection using environment variables."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "farsight_db"),
    )


def _format_sale(row: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if row is None:
        return None
    sale_date = row["sale_date"]
    return {
        "id": int(row["id"]),
        "product_name": row["product_name"],
        "category": row["category"],
        "quantity_sold": int(row["quantity_sold"]),
        "unit_price": float(row["unit_price"]),
        "sale_date": sale_date.isoformat() if isinstance(sale_date, date) else str(sale_date),
    }


def create_sale(
    product_name: str,
    category: str,
    quantity_sold: int,
    unit_price: float,
    sale_date: date,
) -> dict[str, Any]:
    """Insert a new fast food sale record and return it with its generated ID."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = (
            "INSERT INTO sales (product_name, category, quantity_sold, unit_price, sale_date) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        cursor.execute(sql, (product_name, category, quantity_sold, unit_price, sale_date))
        conn.commit()

        new_id = cursor.lastrowid
        return {
            "id": int(new_id),
            "product_name": product_name,
            "category": category,
            "quantity_sold": int(quantity_sold),
            "unit_price": float(unit_price),
            "sale_date": sale_date.isoformat(),
        }
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def get_all_sales() -> list[dict[str, Any]]:
    """Retrieve all sale records ordered by ID ascending."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = (
            "SELECT id, product_name, category, quantity_sold, unit_price, sale_date "
            "FROM sales ORDER BY id ASC"
        )
        cursor.execute(sql)
        return [_format_sale(row) for row in cursor.fetchall()]
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def get_sale_by_id(sale_id: int) -> Optional[dict[str, Any]]:
    """Retrieve a single sale record by ID, or None if not found."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = (
            "SELECT id, product_name, category, quantity_sold, unit_price, sale_date "
            "FROM sales WHERE id = %s"
        )
        cursor.execute(sql, (sale_id,))
        return _format_sale(cursor.fetchone())
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def update_sale(
    sale_id: int,
    product_name: str,
    category: str,
    quantity_sold: int,
    unit_price: float,
    sale_date: date,
) -> Optional[dict[str, Any]]:
    """Update an existing sale record by ID and return the updated record, or None if not found."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        update_sql = (
            "UPDATE sales "
            "SET product_name = %s, category = %s, quantity_sold = %s, "
            "unit_price = %s, sale_date = %s "
            "WHERE id = %s"
        )
        cursor.execute(
            update_sql,
            (product_name, category, quantity_sold, unit_price, sale_date, sale_id),
        )
        conn.commit()

        select_sql = (
            "SELECT id, product_name, category, quantity_sold, unit_price, sale_date "
            "FROM sales WHERE id = %s"
        )
        cursor.execute(select_sql, (sale_id,))
        return _format_sale(cursor.fetchone())
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def delete_sale(sale_id: int) -> int:
    """Delete a sale record by ID and return the number of deleted rows."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        sql = "DELETE FROM sales WHERE id = %s"
        cursor.execute(sql, (sale_id,))
        conn.commit()
        return cursor.rowcount
    except Error:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()
