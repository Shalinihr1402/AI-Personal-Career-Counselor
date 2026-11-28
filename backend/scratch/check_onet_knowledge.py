import zipfile, csv, io
with zipfile.ZipFile(r'C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend\data\onet_raw.zip') as z:
    with z.open('db_31_0_text/Knowledge.txt') as f:
        reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'), delimiter='\t')
        rows = [r for r in reader if r.get('O*NET-SOC Code') == '11-9111.00' and r.get('Scale ID') == 'IM']
        sorted_k = sorted(rows, key=lambda x: float(x.get('Data Value', 0)), reverse=True)
        print('Top Knowledge for 11-9111.00:')
        for r in sorted_k[:10]:
            print(f"  {r.get('Element Name')}: {r.get('Data Value')}")

    with z.open('db_31_0_text/Work Activities.txt') as f:
        reader = csv.DictReader(io.TextIOWrapper(f, 'utf-8'), delimiter='\t')
        rows = [r for r in reader if r.get('O*NET-SOC Code') == '11-9111.00' and r.get('Scale ID') == 'IM']
        sorted_a = sorted(rows, key=lambda x: float(x.get('Data Value', 0)), reverse=True)
        print('\nTop Work Activities for 11-9111.00:')
        for r in sorted_a[:10]:
            print(f"  {r.get('Element Name')}: {r.get('Data Value')}")
