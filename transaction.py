import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom
from typing import Iterable, List, Tuple


def get_csv_headers(csv_path: str | Path) -> List[str]:
    """Return the CSV headers as a list."""
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or []


def csv_to_xml(csv_path: str | Path, xml_path: str | Path) -> Tuple[int, List[str]]:
    """
    Convert a CSV file to a flat XML with Transaction attributes.
    Returns (row_count, headers).
    """
    headers = get_csv_headers(csv_path)
    root = ET.Element("Transactions")
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ET.SubElement(root, "Transaction", attrib=row)

    xml_str = ET.tostring(root, encoding="utf-8")
    parsed = minidom.parseString(xml_str)
    pretty_xml = parsed.toprettyxml(indent="  ", encoding="utf-8")

    with open(xml_path, "wb") as f:
        f.write(pretty_xml)

    return len(root.findall("Transaction")), headers


if __name__ == "__main__":
    count, _ = csv_to_xml("transactions.csv", "transactions.xml")
    print(f"Wrote transactions.xml with {count} Transaction elements.")
