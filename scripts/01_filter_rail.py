"""Keep every UK Find a Tender process whose buyer is a GB rail body. In: OCP Data Registry yearly files. Out: rail.jsonl"""
import gzip,json,re,sys,collections
SRC,OUT=sys.argv[1:3]
RAIL=re.compile(r"network rail|high speed (two|2|1)|\bhs1\b|\bhs2\b|transport for london|london underground|rail for london|crossrail|docklands light|great british railways|dft operator|\bdfto\b|transport for wales|\btfw\b|amey infrastructure wales|scotrail|caledonian sleeper|scottish rail holdings|network rail infrastructure|\brssb\b|rail safety|rail delivery group|\bLNER\b|london north eastern railway|northern trains|transpennine|transpennine express|southeastern|se trains|south western railway|c2c|greater anglia|great western railway|west midlands trains|govia|thameslink|east midlands railway|abellio|merseyrail|merseytravel|arriva rail|chiltern railway|crosscountry|xc trains|avanti|first (trenitalia|greater western|mtr)|\bnexus\b|tyne and wear passenger|east west rail|office of rail|translink|northern ireland railways|railway|metrolink|supertram|strathclyde partnership for transport|heathrow express|eurostar|freightliner|db cargo|angel trains|porterbrook|eversholt",re.I)
DROP=re.compile(r"translink|northern ireland railways|east west railway? station museum|railway museum|railway housing|heritage railway|railway children",re.I)
names=collections.Counter(); n=0; seen={}
for y in range(2021,2027):
    for l in gzip.open(f'{SRC}/fts{y}.jsonl.gz','rt'):
        n+=1; r=json.loads(l)
        b=(r.get('buyer') or {}).get('name') or ' / '.join(p.get('name','') for p in r.get('parties',[]) if 'buyer' in p.get('roles',[]))
        if RAIL.search(b) and not DROP.search(b): names[b]+=1; r['_y']=y; r['_buyer']=b; seen[r['ocid'],r.get('id')]=r
with open(OUT,'w') as f:
    for r in seen.values(): f.write(json.dumps(r)+'\n')
print(n,'processes read;',len(seen),'rail'); print(names.most_common(90))
