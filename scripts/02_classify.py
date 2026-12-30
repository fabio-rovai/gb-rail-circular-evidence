"""Pick the rail contracts that buy, look after or remove physical assets, tag their material stream and stage, look for circular wording, find end dates."""
import json,re,sys,csv,collections
SRC,OUT=sys.argv[1:3]
NOT=re.compile(r"felixstowe|schools trust|academy trust|office of rail|rssb|rail safety|rail delivery group",re.I)
S=[ # stream, pattern on title + lot titles + CPV descriptions + first 600 characters of description
('Rolling stock',r"rolling stock|\btrains?\b.{0,40}(overhaul|refurb|maint|component|fleet)|bogie|wheelset|traction (motor|equipment)|class ?\d{3}|locomotive|carriage|gearbox|\bfleet\b.{0,30}(maint|overhaul|component)|(maint|overhaul|refurb|repair).{0,60}(vehicle|unit|train|fleet)|railway.{0,20}(vehicles|coach)"),
('Rail and track',r"\brails?\b.{0,25}(steel|grind|weld|fasten|supply of|milling)|steel rail|running rail|conductor rail|switches (and|&) crossings|\bs&c\b|track (renewal|work|component|material|maint|system)|trackwork|permanent way|p-?way"),
('Sleepers',r"sleeper(?!.{0,15}(service|train|limited|operator|guest))|railway ties|bearers"),
('Ballast and aggregates',r"ballast|aggregate"),
('Signalling and electronics',r"signal|interlocking|axle counter|telecom|etcs|level crossing|relay|cctv|customer information (screen|system)|ticket (machine|gate)|gateline|points? (machine|heating)"),
('Power and overhead line',r"overhead line|\bole\b|catenary|electrification|traction power|substation|transformer|switchgear|\bcables?\b"),
('Civils and structures',r"bridge|tunnel|earthwork|embankment|viaduct|structures|drainage|civil engineering|fencing|piling"),
('Stations and buildings',r"station (refurb|improv|build|works|upgrade|enhance|fabric)|building(s)? (works|maint|fabric)|\broof|lift(s)?\b|escalator|platform|canop|depot (works|improv|upgrade)|construction work|fit-?out|facilities management"),
('Uniforms and workwear',r"uniform|workwear|\bppe\b|clothing|footwear"),
('Seats and interiors',r"seat|moquette|interior|carpet|upholster|floor cover"),
('IT and small equipment',r"laptop|tablets?\b|computer equipment|mobile (phone|device)|hardware|hand-?held"),
('Waste, scrap and recycling',r"waste|scrap|recycl|skip hire|disposal of (?!risk)|surplus|asbestos")]
S=[(a,re.compile(b,re.I|re.S)) for a,b in S]
SERVICE=re.compile(r"recruit|consultan|audit|insurance|legal|advert|media (buying|agency)|market research|training|software|licen[cs]e|occupational health|banking|payroll|taxi|bus (service|contract|route)|catering|translation|survey(?!or)|legal|advis",re.I)
T=collections.OrderedDict([('reuse',r"\bre-?us(e|ed|ing|able)\b"),('refurbish or remanufacture',r"refurbish|re-?manufactur|recondition|re-?life|re-?furb"),('repair or overhaul',r"\brepairs?\b|overhaul|life extension|extend(ing)? the life"),('recycle or recover',r"recycl|reclaim|salvag|recovery of material|second[- ]hand"),('circular economy',r"circular(ity)?\b(?! route)|circular economy"),('waste or disposal',r"\bwaste\b|\bdispos|\bscrap")])
T={k:re.compile(v,re.I) for k,v in T.items()}
P={}
for l in open(SRC):
    r=json.loads(l)
    if NOT.search(r['_buyer']): continue
    if r['ocid'] not in P or (r.get('date') or '')>(P[r['ocid']].get('date') or ''): P[r['ocid']]=r
rows=[]
for o,r in P.items():
    t=r.get('tender') or {}; lots=t.get('lots') or []
    cpv=[c.get('description','') for i in (t.get('items') or []) for c in ([i.get('classification')] if i.get('classification') else [])+(i.get('additionalClassifications') or []) if c]
    if t.get('classification'): cpv.append(t['classification'].get('description') or '')
    title=t.get('title') or ''; d=t.get('description') or ''
    full=' \n '.join([title,d]+[(x.get('title') or '')+' '+(x.get('description') or '') for x in lots]+[a.get('title') or '' for a in r.get('awards') or []]+[(c.get('title') or '')+' '+(c.get('description') or '') for c in r.get('contracts') or []])
    head=' \n '.join([title]+[x.get('title') or '' for x in lots]+cpv)
    stream=next((n for n,p in S if p.search(title)),None) or next((n for n,p in S if p.search(head)),None)
    if SERVICE.search(title) and not stream=='Waste, scrap and recycling': stream=None
    ends=[]
    for x in lots+(r.get('contracts') or [])+(r.get('awards') or []):
        for k in ('contractPeriod','period'):
            e=(x.get(k) or {}).get('endDate') or (x.get(k) or {}).get('maxExtentDate')
            if e: ends.append(e[:10])
    v=[]
    for x in [t]+(r.get('contracts') or [])+(r.get('awards') or []):
        a=(x.get('value') or {}).get('amount')
        if a: v.append(a)
    rows.append(dict(ocid=o,buyer=r['_buyer'],date=(r.get('date') or '')[:10],title=title,stream=stream or '',cpv='; '.join(dict.fromkeys(cpv))[:200],words=len(full.split()),end=max(ends) if ends else '',value=max(v) if v else '',status=t.get('status') or '',awarded=bool(r.get('contracts') or r.get('awards')),category=t.get('mainProcurementCategory') or '',**{k:int(bool(p.search(full))) for k,p in T.items()},text=full))
json.dump(rows,open(OUT,'w'))
A=[r for r in rows if r['stream']]
print(len(P),'processes;',len(A),'physical asset or material')
print(f"{'stream':32}{'n':>5}"+''.join(f'{k[:12]:>14}' for k in T)+'   end27-31')
for s in [x[0] for x in S]:
    q=[r for r in A if r['stream']==s]
    print(f"{s:32}{len(q):5}"+''.join(f"{sum(r[k] for r in q):14}" for k in T)+f"{sum('2027'<=r['end'][:4]<='2031' for r in q):8}")
