"""Hand labels for contracts with a stated end date from 2027 to 2031 (every title read one by one, 30 Dec 2026), then counts by asset family and year."""
import json,re,sys,csv,collections
r=json.load(open(sys.argv[1])); out=sys.argv[2]
for x in r:
    if re.search('thameslink southern great northern',x['buyer'],re.I): x['b']='Govia Thameslink Railway'
OUT={102:'bus stops',412:'cleaning',454:'cleaning',421:'road vehicles',465:'computer hardware',472:'rescue service',364:'rescue service',538:'seasonal staff',631:'vegetation survey',643:'labour',652:'training simulator',680:'road vehicle charging',681:'customer service',381:'wifi service',605:'hire',686:'security',376:'drain clearance',298:'market enquiry on telecoms',647:'survey radar',544:'lease extended beyond the stated date',545:'lease extended beyond the stated date',546:'lease extended beyond the stated date'}
F={}
def f(n,s):
    for i in s.split(): F[int(i)]=n
f('Wheelsets, bogies and dampers','325 352 393 414 462 510 556 599 615 687 716 720 725')
f('Doors and inter-car barriers','50 289 423 436 485 530 534 655 669')
f('Heating, cooling and ventilation','309 476 509 536 676 678 730')
f('Electrical, batteries, lighting and control','252 475 499 503 537 542 570 573 577 612 623 635 651 691 707')
f('Brakes, air systems, filters and general spares','307 310 311 391 408 409 430 445 458 571 613 677 713 718')
f('Seats, windscreens and body','471 607 685 348')
f('Whole-train overhaul and maintenance','343 347 440 447 448 451 466 474 508 512 555 565 572 585 595 616 628 641 656 657 684 699')
f('Trains bought or leased','56 81 137 544 545 546 667')
f('Track machines, wagons and road-rail plant','387 428 470 594 596 610 619 675')
f('Workshop and depot equipment','297 443 649 662 674')
STREAM={543:'Stations and buildings',446:'Stations and buildings',626:'Stations and buildings',338:'Power and overhead line'}
rows=[]
for i,x in enumerate(r):
    if not '2027'<=x['end'][:4]<='2031': continue
    if i in OUT: continue
    s=STREAM.get(i,x['stream'])
    if s in('Rolling stock','Seats and interiors') and i not in F: print('UNLABELLED',i,x['title'])
    rows.append(dict(ocid=x['ocid'],buyer=x['b'],title=x['title'],family=F.get(i) or s,train=int(i in F),end_year=int(x['end'][:4]),end_date=x['end'],published=x['date'],status=x['status'],kind={'B':'buy or lease','M':'maintain, repair or overhaul','W':'renewal or works','R':'remove'}[x['act2']]))
print('listed',sum('2027'<=x['end'][:4]<='2031' for x in r),'left out',len(OUT),'kept',len(rows))
c=collections.Counter(x['family'] for x in rows)
for k,v in c.most_common(): print(v,k,dict(sorted(collections.Counter(x['end_year'] for x in rows if x['family']==k).items())))
print('train families',sum(x['train'] for x in rows)); print('year',sorted(collections.Counter(x['end_year'] for x in rows).items()))
print(collections.Counter(x['kind'] for x in rows)); print(collections.Counter(x['buyer'] for x in rows).most_common())
print('status',collections.Counter(x['status'] for x in rows))
w=csv.DictWriter(open(out,'w',newline=''),fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
# whole cleaned set
nw=[x for x in r if x['stream']!='Waste, scrap and recycling']
for x in nw:
    if 'Circular Hollow' in x['title']: x['circular economy']=0   # steel tube shape, not the circular economy
circ=[x for x in nw if x['reuse'] or x['recycle or recover'] or x['circular economy']]
print('clean total',len(r),'non-waste',len(nw),'circular words',len(circ)); L=[x for x in nw if x['words']>=300]; print('long',len(L),sum(x in circ for x in L))
import statistics; print('median words',statistics.median(x['words'] for x in nw)); print(collections.Counter(x['act2'] for x in r)); print('refurb/repair words',sum(bool(x['refurbish or remanufacture'] or x['repair or overhaul']) for x in nw)); print('dates',min(x['date'] for x in r),max(x['date'] for x in r))
for x in circ: print('*',x['b'],'|',x['title'][:90],'|',[k for k in('reuse','recycle or recover','circular economy') if x[k]])
