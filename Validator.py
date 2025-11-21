from pathlib import Path

from lxml import etree


def validate_xml(xsd_path: str | Path, xml_path: str | Path) -> bool:
    """Validate an XML file against an XSD schema."""
    schema = etree.XMLSchema(etree.parse(str(xsd_path)))
    try:
        doc = etree.parse(str(xml_path))
        schema.assertValid(doc)
        print("OK. XML is valid against the schema.")
        return True
    except etree.DocumentInvalid:
        print("INVALID XML. Schema validation failed.")
        for i, err in enumerate(schema.error_log):
            if i >= 10:
                print("... (more errors omitted)")
                break
            print(f"- {err.message}")
        return False


if __name__ == "__main__":
    validate_xml("transactions.xsd", "transactions.xml")
