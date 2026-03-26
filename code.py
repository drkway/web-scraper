import csv,sys
with open('jobs.csv', encoding='utf-8') as f:
    r = csv.DictReader(f)
    for i,row in enumerate(r, 1):
        u = row.get('url','')
        print(i, repr(u))
        if i >= 20:
            break
