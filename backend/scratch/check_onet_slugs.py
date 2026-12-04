import json

with open(r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_careers.json", encoding="utf-8") as f:
    careers = json.load(f)

keywords = ["coach", "athlete", "fitness", "recreation", "graphic", "software", "web", "accountant", "physician", "nurse", "psycholog", "counselor", "electrician", "mechanic", "machinist"]
for kw in keywords:
    matches = [(c["title"], c["slug"], c.get("field")) for c in careers if kw in c["title"].lower()][:4]
    print(f"[{kw}]: {matches}")
