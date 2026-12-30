"""Average fleet age and vehicle counts by operator, from ORR tables 6313 and 6314 in data/."""
import pandas as pd,glob,re,csv,sys
S='data/'
def tab(t):
    for n,d in pd.read_excel(glob.glob(S+f'table-{t}-*.ods')[0],sheet_name=None,header=None,engine='odf').items():
        if n.startswith(t): return d
    raise SystemExit(t)
def head(d):
    for i in range(len(d)):
        if str(d.iloc[i,0]).strip().startswith('Time period'): return i
a=tab('6313'); h=head(a); 
n=lambda c:re.sub(r'\s*\((years|number).*','',str(c).replace('\n',' ')).strip()
ops=[n(c) for c in a.iloc[h]]; yrs=[int(re.search(r'20\d\d',str(x)).group()) for x in a.iloc[h+1:,0]]
age={ops[j]:dict(zip(yrs,a.iloc[h+1:,j])) for j in range(1,len(ops))}
veh={}
for nme,d in pd.read_excel(glob.glob(S+'table-6314-*.ods')[0],sheet_name=None,header=None,engine='odf').items():
    if not nme.startswith('6314'): continue
    cur=None
    for i in range(len(d)):
        c=str(d.iloc[i,0]).strip()
        if c.startswith('Time period'): cur=[n(x) for x in d.iloc[i]]
        m=re.match(r'As of 31 March (20\d\d)',c)
        if m and cur:
            for j in range(1,len(cur)):
                try: veh.setdefault(cur[j],{}).setdefault(int(m.group(1)),0); veh[cur[j]][int(m.group(1))]+=float(d.iloc[i,j])
                except: pass
print({y:veh['Total'].get(y) for y in range(2019,2027)})
rows=[]
for o in age:
    if o.startswith('All') or o not in veh: 
        if not o.startswith('All'): print('no vehicles',o)
        continue
    A=age[o]
    if not isinstance(A[2026],(int,float)): continue
    # years in a row the average rose by about one year (no real change in fleet)
    k=0
    for y in range(2026,2009,-1):
        try: d=float(A[y])-float(A[y-1])
        except: break
        if d>=0.9: k+=1
        else: break
    best=min(((float(A[y])-float(A[y-1]),y) for y in range(2021,2027) if isinstance(A[y-1],(int,float))),default=(0,0))
    rows.append((o,int(veh[o][2026]),float(A[2026]),k,round(best[0],2),best[1],int(veh[o].get(2021,0) or 0)))
rows.sort(key=lambda r:-r[2])
for r in rows: print(*r,sep=' | ')
print(sum(r[1] for r in rows),sum(r[1] for r in rows if r[2]>20),sum(r[1] for r in rows if r[2]>20)/sum(r[1] for r in rows))
print('two or more years unchanged and over 20:',[(r[0],r[1]) for r in rows if r[2]>20 and r[3]>=2])
with open('data/fleet_age_2026.csv','w') as f:
    w=csv.writer(f); w.writerow(['operator','vehicles_2026','average_age_2026','years_in_a_row_ageing_by_0.9_or_more','largest_one_year_fall_since_2021','year_of_fall','vehicles_2021']); w.writerows(rows)
