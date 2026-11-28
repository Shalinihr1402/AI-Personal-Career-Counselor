import json

with open("backend/data/onet_careers.json", "r", encoding="utf-8") as f:
    careers = json.load(f)

for c in careers:
    if "low vision" in c["title"].lower():
        print(c["title"])
        print("skills:", c.get("skills"))
        print("tools:", c.get("software_tools"))
        print("alts:", c.get("alternate_titles")[:5])
