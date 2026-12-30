"""Combine the two readings, keep contracts both call a physical railway asset, and report counts, wording, dates and values."""
import json,sys,re,collections,statistics as st
rows=json.load(open(sys.argv[1])); out=sys.argv[2]
M={'Rolling stock':'A','Rail and track':'B','Sleepers':'C','Ballast and aggregates':'D','Signalling and electronics':'E','Power and overhead line':'F','Civils and structures':'G','Stations and buildings':'H','Uniforms and workwear':'I','Seats and interiors':'J','IT and small equipment':'K','Waste, scrap and recycling':'L'}
INV={v:k for k,v in M.items()}
read=[r for r in rows if r['s2']]
phys=[r for r in read if r['s2'] in INV and r['act2']!='S']
same=[r for r in phys if M[r['stream']]==r['s2']]
print('read by both',len(read),'| second reader says physical',len(phys),'| same stream',len(same),f'{len(same)/len(phys):.0%}')
W=['reuse','refurbish or remanufacture','repair or overhaul','recycle or recover','circular economy','waste or disposal']
def money(r):
    try: v=float(r['value']); return v if 1000<=v<=5e9 else None
    except: return None
T=[]
for k in M:
    q=[r for r in same if r['stream']==k]
    if not q: continue
    v=[money(r) for r in q if money(r)]
    T.append(dict(stream=k,n=len(q),buy=sum(r['act2']=='B' for r in q),maintain=sum(r['act2']=='M' for r in q),works=sum(r['act2']=='W' for r in q),remove=sum(r['act2']=='R' for r in q),reuse=sum(r['reuse'] for r in q),refurb=sum(r['refurbish or remanufacture'] for r in q),any_circ=sum(bool(r['reuse'] or r['recycle or recover'] or r['circular economy']) for r in q),end2731=sum('2027'<=r['end'][:4]<='2031' for r in q),dated=sum(bool(r['end']) for r in q),median_words=st.median(r['words'] for r in q),valued=len(v),median_value=st.median(v) if v else None))
for t in T: print(t)
tot={k:sum(t[k] for t in T) for k in ('n','buy','maintain','works','remove','reuse','refurb','any_circ','end2731','dated')}; print('TOTAL',tot)
nw=[r for r in same if r['stream']!='Waste, scrap and recycling']; c=[r for r in nw if r['reuse'] or r['recycle or recover'] or r['circular economy']]
print('non-waste',len(nw),'with circular words',len(c),f'{len(c)/len(nw):.1%}')
lng=[r for r in nw if r['words']>=300]; cl=[r for r in lng if r['reuse'] or r['recycle or recover'] or r['circular economy']]; print('long notices (300+ words)',len(lng),'with',len(cl),f'{len(cl)/max(1,len(lng)):.1%}')
yr=collections.Counter(r['end'][:4] for r in same if '2027'<=r['end'][:4]<='2031'); print('ends',sorted(yr.items()))
print('buyers',collections.Counter(r['buyer'] for r in same).most_common(8)); print('dates',min(r['date'] for r in same),max(r['date'] for r in same))
json.dump(dict(table=T,total=tot,ends=dict(yr)),open(out,'w'))
json.dump(same,open(out.replace('summary','same'),'w'))
for r in c: print('*',r['buyer'][:28],'|',' '.join(r['title'].split())[:90],'|',[w for w in W if r[w]])
