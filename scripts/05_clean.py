"""Drop fuel, cancelled and withdrawn processes and repeated notices, merge buyer-name variants, list contracts ending 2027 to 2031 for reading by hand."""
import json,re,sys
r=json.load(open(sys.argv[1])); out=sys.argv[2]
def norm(b):
    b=re.sub(r'\(.*?\)','',b.lower()); b=re.sub(r'\b(limited|ltd|plc)\b\.?','',b); b=re.sub(r'[ .]+$','',' '.join(b.split()))
    for k,v in [('transport for london','Transport for London'),('london underground','Transport for London'),('docklands','Transport for London'),('network rail','Network Rail'),('northern','Northern'),('transport for wales','Transport for Wales'),('tfw','Transport for Wales'),('scotrail','ScotRail'),('first greater western','Great Western Railway'),('transpennine','TransPennine Express'),('se trains','Southeastern'),('hs2','HS2'),('high speed two','HS2'),('chiltern','Chiltern'),('strathclyde','Strathclyde Partnership for Transport'),('c2c','c2c'),('south western','South Western Railway'),('tyne and wear','Nexus'),('london north eastern','LNER')]:
        if k in b: return v
    return b.title()
n0=len(r); n={'start':n0}
for x in r: x['title']=' '.join(x['title'].split()); x['b']=norm(x['buyer'])
r=[x for x in r if not re.search(r'gas oil|en590',x['title'],re.I)]; n['after fuel']=len(r)
r=[x for x in r if x['status'] not in('cancelled','withdrawn','unsuccessful')]; n['after cancelled']=len(r)
best={}
for x in sorted(r,key=lambda x:x['date']): best[(x['b'],x['title'].lower())]=x
r=list(best.values()); n['after repeats']=len(r); print(n)
json.dump(r,open(out,'w'))
for i,x in enumerate(r):
    if '2027'<=x['end'][:4]<='2031': print(i,x['b'][:14],x['end'][:4],x['stream'][:11],x['act2'],x['title'][:105],sep='|')
