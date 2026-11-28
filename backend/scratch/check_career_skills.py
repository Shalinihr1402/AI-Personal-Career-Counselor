import json

with open(r'C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_careers.json', 'r', encoding='utf-8') as f:
    careers = json.load(f)

for title in [
    'Software Developers',
    'Data Scientists',
    'Graphic Designers',
    'Market Research Analysts and Marketing Specialists',
    'Medical and Health Services Managers',
    'Civil Engineers',
    'Clinical Research Coordinators'
]:
    c = next((x for x in careers if x.get('title') == title), None)
    if c:
        print("="*50)
        print("Career:", c.get('title'))
        print("Skills:", c.get('skills'))
        print("Software Tools:", c.get('software_tools'))
