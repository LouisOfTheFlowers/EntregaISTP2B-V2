from lxml import etree


xml_file = "sub_transactions.xml"

tree = etree.parse(xml_file)


amounts_over_1000 = tree.xpath("//Transaction[number(@amount) > 2000]/@amount")

print("Fraud transaction amounts > 2000:")
for val in amounts_over_1000:
    print(val)


