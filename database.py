import os
import sqlite3
import xml.etree.ElementTree as ET
from typing import List


DB_PATH = os.getenv("DB_PATH", "transactions.db")


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection for the database file."""
    return sqlite3.connect(DB_PATH)


def ensure_database_and_table() -> None:
    """Ensure the generic transactions_xml table exists."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions_xml (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            xml TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def load_transactions_from_xml_string(xml_data: str) -> int:
    """
    Receive XML as string, store each Transaction element verbatim in the DB.
    Returns the number of Transaction elements processed.
    """
    ensure_database_and_table()

    root = ET.fromstring(xml_data)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions_xml")

    count = 0
    for t in root.findall("Transaction"):
        xml_str = ET.tostring(t, encoding="unicode")
        cursor.execute("INSERT INTO transactions_xml (xml) VALUES (?)", (xml_str,))
        count += 1

    conn.commit()
    conn.close()
    return count


def fetch_all_transaction_elements() -> List[ET.Element]:
    """Load all stored Transaction elements from the database."""
    ensure_database_and_table()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT xml FROM transactions_xml")
    rows = cursor.fetchall()
    conn.close()

    elements = []
    for (xml_str,) in rows:
        try:
            elements.append(ET.fromstring(xml_str))
        except ET.ParseError:
            continue
    return elements


if __name__ == "__main__":
    tree = ET.parse("transactions.xml")
    xml_str = ET.tostring(tree.getroot(), encoding="unicode")
    processed = load_transactions_from_xml_string(xml_str)
    print(f"Dados carregados: {processed} registos processados.")
