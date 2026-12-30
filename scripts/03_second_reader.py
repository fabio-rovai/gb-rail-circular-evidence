"""Second, independent reading. A local language model reads only buyer, title and product category (never the first route's answer)."""
import json,re,sys,urllib.request,concurrent.futures as cf
SRC,OUT=sys.argv[1:3]
NOTRAIL=re.compile(r"\bbus(es)?\b|ferry|ferries|highway|kingsway|queensway|mersey tunnel|\bKW\b|\bQW\b|cycle|river services|taxi|woolwich|\bcoach(es)? (hire|service)|road (safety|user|traffic)|traffic signal|street|metro ?mayor",re.I)
R=[r for r in json.load(open(SRC)) if r['stream'] and not NOTRAIL.search(r['title'])]
STREAMS={'A':'trains and train parts','B':'rail, track, switches','C':'sleepers','D':'ballast, aggregates','E':'signalling, telecoms, ticket and passenger information equipment','F':'power supply, overhead line, cables','G':'bridges, tunnels, earthworks, drainage, civil works','H':'stations, buildings, depots, lifts, escalators','I':'uniforms, workwear','J':'seats, furniture, interiors','K':'IT and small equipment','L':'waste, scrap, disposal','N':'none: a service with no physical railway asset'}
P="For each numbered UK rail contract give two letters.\nFirst letter, main subject:\n"+'\n'.join(f'{k} = {v}' for k,v in STREAMS.items())+"\nSecond letter, main action:\nB = buy new items\nM = maintain, repair, overhaul or refurbish what exists\nW = renewal, upgrade or building works\nR = remove, scrap or dispose\nS = design, advice, software or other service\nAnswer one line per contract, exactly like '7: A M'. No other text.\n\n"
def ask(b):
    q=P+'\n'.join(f"{i}: {r['buyer'][:40]} | {' '.join(r['title'].split())[:140]} | {r['cpv'][:80]}" for i,r in b)
    d=json.dumps(dict(messages=[dict(role='user',content=q)],temperature=0,max_tokens=500,chat_template_kwargs=dict(enable_thinking=False))).encode()
    x=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:1111/v1/chat/completions',d,{'Content-Type':'application/json'}),timeout=300))['choices'][0]['message']['content']
    return {int(m[0]):m[1:] for m in re.findall(r'(\d+):\s*([A-LN])\s+([BMWRS])',x)}
E=list(enumerate(R)); B=[E[i:i+30] for i in range(0,len(E),30)]; got={}
with cf.ThreadPoolExecutor(4) as ex:
    for g in ex.map(ask,B): got.update(g); print(len(got),end=' ',flush=True)
for i,r in E: r['s2'],r['act2']=got.get(i,('',''))
json.dump(R,open(OUT,'w')); print('\nread',len(got),'of',len(R))
