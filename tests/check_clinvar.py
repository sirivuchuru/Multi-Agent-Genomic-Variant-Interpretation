from pprint import pprint

from src.retrieval.structured_rag import (
    get_clinvar_xml,
    parse_clinvar_xml,
)


xml = get_clinvar_xml("rs121913529")

print("\n==============================")
print("CLINVAR XML")
print("==============================")

print(f"XML characters: {len(xml)}")


evidence = parse_clinvar_xml(xml)


print("\n==============================")
print("PARSED CLINVAR EVIDENCE")
print("==============================")

pprint(evidence)