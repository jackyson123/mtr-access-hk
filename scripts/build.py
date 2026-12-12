import csv, json, datetime, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
lines=list(csv.DictReader(open('data/mtr_lines_and_stations.csv',encoding='utf-8-sig')))
fac=list(csv.DictReader(open('data/barrier_free_facilities.csv',encoding='utf-8-sig')))
cat={r['Item_Code']:r for r in csv.DictReader(open('data/barrier_free_facility_category.csv',encoding='utf-8-sig'))}
stations={}
for r in lines:
    s=stations.setdefault(r['Station ID'],{"id":r['Station ID'],"zh":r['Chinese Name'],"en":r['English Name'],"lines":[],"facilities":[]})
    if r['Line Code'] not in s["lines"]: s["lines"].append(r['Line Code'])
seq={}
for r in lines:
    if r['Sequence']: seq.setdefault((r['Line Code'],r['Direction']),[]).append((float(r['Sequence']),r['Station ID']))
edges=set()
for (line,d),lst in seq.items():
    lst.sort()
    for (_,a),(_,b) in zip(lst,lst[1:]): edges.add((a,b,line))
for r in fac:
    if r['Value']=='Y' and r['Station_No'] in stations:
        c=cat.get(r['Key'],{})
        stations[r['Station_No']]["facilities"].append({"code":r['Key'],"zh":c.get('Facility_Zh',''),"cat":c.get('Category_Zh',''),"exit":r['AJTextZh']})
data={"stations":sorted(stations.values(),key=lambda x:x['zh']),"edges":[list(e) for e in edges],"updated":datetime.date.today().isoformat(),"source":"港鐵開放數據 DATA.GOV.HK"}
json.dump(data,open('data.json','w'),ensure_ascii=False)
try:
    lift=json.load(open('lift-works.json'))
except Exception:
    lift={}
html=open('template.html').read().replace('__DATA__',json.dumps(data,ensure_ascii=False))
html=html.replace('__LIFT_WORKS__',json.dumps(lift,ensure_ascii=False)).replace('__LIFT_UPDATED__',data['updated'])
open('index.html','w').write(html)
print(len(data['stations']),'stations')
