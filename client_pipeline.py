import os
import time
import xmlrpc.client
from pathlib import Path

from Validator import validate_xml
from transaction import csv_to_xml, get_csv_headers


CSV_PATH = Path(os.getenv("CSV_PATH", "transactions.csv"))
XML_PATH = Path(os.getenv("XML_PATH", "transactions.xml"))
XSD_PATH = Path(os.getenv("XSD_PATH", "transactions.xsd"))
RPC_SERVER_URL = os.getenv("RPC_SERVER_URL", "http://server:8000/")
XPATH_QUERY = os.getenv("XPATH_QUERY", "//Transaction/@*")
XPATH_SAMPLE_LIMIT = int(os.getenv("XPATH_SAMPLE_LIMIT", "5"))


def build_schema_xml(headers: list[str]) -> str:
    """
    Build an XSD schema with one Transaction element containing attributes
    for every CSV column. Attributes are optional and typed as string to
    allow arbitrary input.
    """
    attrs = "\n".join(
        f'            <xs:attribute name="{h}" type="xs:string" use="optional" />'
        for h in headers
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<xs:schema attributeFormDefault="unqualified" elementFormDefault="qualified" xmlns:xs="http://www.w3.org/2001/XMLSchema">
  <xs:element name="Transactions">
    <xs:complexType>
      <xs:sequence>
        <xs:element maxOccurs="unbounded" name="Transaction">
          <xs:complexType>
{attrs}
          </xs:complexType>
        </xs:element>
      </xs:sequence>
    </xs:complexType>
  </xs:element>
</xs:schema>
"""


def write_schema(path: Path, headers: list[str]) -> None:
    """Write a dynamic XSD schema to disk based on the CSV headers."""
    schema = build_schema_xml(headers)
    path.write_text(schema, encoding="utf-8")


def wait_for_server(url: str, retries: int = 30, delay: float = 1.0):
    """Wait for the XML-RPC server to be reachable and return a proxy."""
    proxy = xmlrpc.client.ServerProxy(url, allow_none=True)
    for attempt in range(1, retries + 1):
        try:
            proxy.system.listMethods()
            return proxy
        except Exception as exc:
            print(f"[{attempt}/{retries}] Waiting for server {url} ({exc})")
            time.sleep(delay)
    raise RuntimeError(f"RPC server not reachable at {url} after {retries} tries")


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

    headers = get_csv_headers(CSV_PATH)
    if not headers:
        raise ValueError(f"No headers found in CSV: {CSV_PATH}")

    print("1) Writing dynamic XSD schema from headers...")
    write_schema(XSD_PATH, headers)
    print(f"   -> Wrote schema to {XSD_PATH}")

    print("2) Generating XML from CSV...")
    total, _ = csv_to_xml(CSV_PATH, XML_PATH)
    print(f"   -> Wrote {XML_PATH} with {total} Transaction elements.")

    print("3) Validating XML against schema...")
    if not validate_xml(XSD_PATH, XML_PATH):
        raise SystemExit(1)

    print(f"4) Waiting for RPC server at {RPC_SERVER_URL}...")
    proxy = wait_for_server(RPC_SERVER_URL)

    print(f"5) Uploading {XML_PATH} to server...")
    with open(XML_PATH, encoding="utf-8") as f:
        xml_data = f.read()
    processed = proxy.upload_transactions_xml(xml_data)
    print(f"   -> Server stored {processed} transactions.")

    print(f"6) Running XPath query against DB-backed XML: {XPATH_QUERY}")
    results = proxy.query_xpath(XPATH_QUERY)
    for ix, item in enumerate(results[:XPATH_SAMPLE_LIMIT], start=1):
        print(f"   [{ix}] {item}")
    if len(results) > XPATH_SAMPLE_LIMIT:
        print(f"   ... {len(results) - XPATH_SAMPLE_LIMIT} more results omitted")


if __name__ == "__main__":
    main()
