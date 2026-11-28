import json
with open(r'C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_careers.json', 'r', encoding='utf-8') as f:
    careers = json.load(f)
fields = {}
for c in careers:
    fld = c.get('field', 'General')
    fields[fld] = fields.get(fld, 0) + 1
for k, v in sorted(fields.items(), key=lambda x: x[1], reverse=True):
    print(f"{k}: {v}")
