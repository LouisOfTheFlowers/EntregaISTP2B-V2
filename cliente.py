import os
import xmlrpc.client


RPC_SERVER_URL = os.getenv("RPC_SERVER_URL", "http://localhost:8000/")

proxy = xmlrpc.client.ServerProxy(RPC_SERVER_URL, allow_none=True)


def main():
    # 1) Send XML to the server (use full transactions.xml so XPath runs on DB contents)
    with open("transactions.xml", encoding="utf-8") as f:
        xml_data = f.read()

    processed = proxy.upload_transactions_xml(xml_data)
    print(f"{processed} transactions loaded into the DB by the server.")

    # 2) Existing SQL-based queries
    print("\nFrauds (SQL):")
    for row in proxy.get_frauds():
        print(row)

    print("\nTransactions > 2000 (SQL):")
    for row in proxy.get_high_amounts():
        print(row)

    # 3) XPath query over XML rebuilt from DB
    xpath_expr = "//Transaction[number(@amount) > 2000]/@amount"
    print(f"\nAmounts by XPath: {xpath_expr}")
    for val in proxy.query_xpath(xpath_expr):
        print(val)


if __name__ == "__main__":
    main()
