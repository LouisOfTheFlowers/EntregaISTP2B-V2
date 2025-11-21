import xml.etree.ElementTree as ET
from xmlrpc.server import SimpleXMLRPCServer

from lxml import etree

import database


def _load_lxml_elements():
    """Fetch stored Transaction elements and return them as lxml elements."""
    elements = []
    for el in database.fetch_all_transaction_elements():
        try:
            xml_bytes = ET.tostring(el, encoding="utf-8")
            elements.append(etree.fromstring(xml_bytes))
        except Exception:
            continue
    return elements


def upload_transactions_xml(xml_data: str) -> int:
    """Receive XML as a string and load records into SQLite."""
    processed = database.load_transactions_from_xml_string(xml_data)
    print(f"upload_transactions_xml: {processed} transactions processed.")
    return processed


def get_frauds():
    """Return rows whose attribute is_fraud is '1' (if present)."""
    fraudes = []
    for el in _load_lxml_elements():
        is_fraud = (el.attrib.get("is_fraud") or "").strip()
        if is_fraud == "1":
            fraudes.append(dict(el.attrib))
    print(f"{len(fraudes)} fraud rows found.")
    return fraudes


def get_high_amounts():
    """
    Return rows whose amount attribute (if present) is numeric and > 2000.
    Falls back gracefully if the CSV has no amount column.
    """
    trans = []
    for el in _load_lxml_elements():
        amount_raw = el.attrib.get("amount")
        try:
            amount_val = float(amount_raw)
        except (TypeError, ValueError):
            continue
        if amount_val > 2000:
            trans.append(dict(el.attrib))
    print(f"{len(trans)} transactions with value > 2000 found.")
    return trans


def query_xpath(xpath_expr: str):
    """
    Rebuild an XML document from SQLite and apply the received XPath expression.
    Return a list of values/dicts that XML-RPC can serialize.
    """
    root = etree.Element("Transactions")
    for el in _load_lxml_elements():
        root.append(el)

    result = root.xpath(xpath_expr)
    output = []
    for item in result:
        if isinstance(item, etree._Element):
            output.append(dict(item.attrib))
        else:
            output.append(str(item))

    print(f"query_xpath('{xpath_expr}') -> {len(output)} results.")
    return output


# Ensure database/table exist before serving requests
database.ensure_database_and_table()


# Start the RPC server
server = SimpleXMLRPCServer(("0.0.0.0", 8000), allow_none=True)
server.register_introspection_functions()
server.register_function(upload_transactions_xml, "upload_transactions_xml")
server.register_function(get_frauds, "get_frauds")
server.register_function(get_high_amounts, "get_high_amounts")
server.register_function(query_xpath, "query_xpath")

print("RPC server connected to SQLite database (transactions.db).")
print("Listening at: http://0.0.0.0:8000")
print("Functions: upload_transactions_xml(), get_frauds(), get_high_amounts(), query_xpath()")
server.serve_forever()
