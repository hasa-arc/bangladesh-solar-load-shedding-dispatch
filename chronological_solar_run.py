import csv,json,glob
from collections import defaultdict,deque
# load gap
path=glob.glob('/home/hatch/workspace/etfg-2027/data/**/pgcb_V1_raw.csv',recursive=True)[0]
rows=[]
for row in csv.DictReader(open(path,encoding='utf-8-sig')):
 try: gap=float(row['load_shedding']); gen=float(row['generation_mw']); dem=float(row['demand_mw'])
 except: continue
 if gap<0 or gap>5000 or gen>30000 or dem>30000 or row['datetime'][14:16]!='00': continue
 y=int(row['datetime'][:4])
 if 2023<=y<=2025: rows.append({'datetime':row['datetime'],'year':y,'month':int(row['datetime'][5:7]),'hour':int(row['datetime'][11:13]),'gap_mw':gap})
rows=sorted(rows,key=lambda r:r['datetime']); total=sum(r['gap_mw'] for r in rows)
# chronological solar per kWp equal 6 cities
solar={}
for f in glob.glob('/home/hatch/workspace/etfg-2027/data/nasa_hourly/*.json'):
 d=json.load(open(f)); irr=d['properties']['parameter']['ALLSKY_SFC_SW_DWN']
 for stamp,v in irr.items():
  if v is None or v<0: continue
  key=f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[8:10]}:00"
  solar.setdefault(key,[]).append(v/1000*0.86)
for r in rows:
 vals=solar.get(r['datetime'][:13]+':00',[])
 r['solar_per_kwp']=sum(vals)/len(vals) if vals else 0
print('rows',len(rows),'gap',round(total/1000,3),'solar matched',sum(1 for r in rows if r['solar_per_kwp']>0))
# causal exp
hist=defaultdict(deque); EXP=[]
for r in rows:
 h=hist[r['hour']]; EXP.append(sum(h)/len(h) if h else r['gap_mw']); h.append(r['gap_mw'])
 if len(h)>30:h.popleft()
LOADS=[{'name':'E3W','cap':93.75,'origin':[22,23,1,2,3,4,5],'target':[10,11,12,13,14,15],'months':list(range(1,13)),'rebound':0},
{'name':'Cooling','cap':300,'origin':[15,16,17,18,19,20,21,22],'target':[10,11,12,13,14,15],'months':[4,5,6,7,8,9],'rebound':.2},
{'name':'Irrigation','cap':100,'origin':[6,7,16,17,18],'target':[8,9,10,11,12,13,14,15,16],'months':[2,3],'rebound':0}]
def base(P):
 res=[];sur=[]
 for r in rows:
  s=P*r['solar_per_kwp'];res.append(max(0,r['gap_mw']-s));sur.append(max(0,s-r['gap_mw']))
 return res,sur
def flex(P,residual,surplus):
 residual=residual[:];surplus=surplus[:];served={}
 by=defaultdict(list)
 for i,r in enumerate(rows):by[r['datetime'][:10]].append(i)
 for load in LOADS:
  sv=0
  for idxs in by.values():
   if rows[idxs[0]]['month'] not in load['months']:continue
   er={};es={}
   for i in idxs:
    s=P*rows[i]['solar_per_kwp'];er[i]=max(0,EXP[i]-s);es[i]=max(0,s-EXP[i])
   budget=load['cap']*len(load['target']);sched=defaultdict(float);plan=[]
   origins=[i for i in idxs if rows[i]['hour'] in load['origin']];targets=[j for j in idxs if rows[j]['hour'] in load['target']]
   for i in sorted(origins,key=lambda i:-er[i]):
    need=min(er[i],load['cap'],budget)
    for j in sorted(targets,key=lambda j:abs(rows[j]['hour']-rows[i]['hour'])):
     take=min(need,es[j]-sched[j],load['cap']-sched[j],budget)
     if take<=0:continue
     plan.append((i,j,take));sched[j]+=take;need-=take;budget-=take
     if need<=0 or budget<=0:break
   used=defaultdict(float)
   for i,j,take in plan:
    real=min(take,residual[i]/(1-load['rebound']),surplus[j],load['cap']-used[j])
    if real<=0:continue
    residual[i]-=real*(1-load['rebound']);surplus[j]-=real;used[j]+=real;sv+=real
  served[load['name']]=round(sv/1000,3)
 return residual,surplus,served
def storage(residual,surplus,bp=1000,be=4000):
 residual=residual[:];surplus=surplus[:];soc=400 if be==4000 else .1*be;ec=ed=.85**.5
 for i,r in enumerate(rows):
  if surplus[i]>0:
   c=min(bp,surplus[i],(be-soc)/ec);soc+=c*ec;surplus[i]-=c
  if residual[i]>0:
   allowed=max(0,residual[i]-500) if r['hour']<17 else residual[i]
   floor=2000 if r['hour']<17 and be==4000 else (.5*be if r['hour']<17 else .1*be)
   if allowed>0 and soc>floor:
    d=min(bp,allowed,(soc-floor)*ed);soc-=d/ed;residual[i]-=d
 return residual,surplus
def red(res):return round(100*(1-sum(res)/total),2)
out=[]
for P in [576,1000,2000,3000,4000,5500]:
 r0,s0=base(P);a2,_=storage(r0,s0);a3,_,served=flex(P,r0,s0);rf,sf,_=flex(P,r0,s0);a4,_=storage(rf,sf)
 row={'fleet':P,'A1':red(r0),'A2':red(a2),'A3':red(a3),'A4':red(a4),'residual_gwh':round(sum(a4)/1000,3),'served':served}
 out.append(row);print(row)
json.dump(out,open('/home/hatch/workspace/etfg-2027/chronological_results.json','w'),indent=2)

# dependent reruns
def a4(P,cap_scale=1,bp=1000,be=4000,solar_scale=1,offline=0):
    # scale solar in rows temporarily via base override
    res=[];sur=[]
    for r in rows:
        s=P*(1-offline)*solar_scale*r['solar_per_kwp'];res.append(max(0,r['gap_mw']-s));sur.append(max(0,s-r['gap_mw']))
    old=[l['cap'] for l in LOADS]
    for l in LOADS:l['cap']*=cap_scale
    rf,sf,served=flex(P*(1-offline)*solar_scale,res,sur)
    for l,c in zip(LOADS,old):l['cap']=c
    a,_=storage(rf,sf,bp,be)
    return a,served
for P in [3000,5500]:
    a,served=a4(P);print('A4',P,red(a),round(sum(a)/1000,3),served)
    for y in [2023,2024,2025]:
        idx=[i for i,r in enumerate(rows) if r['year']==y];print(' year',y,round(100*(1-sum(a[i] for i in idx)/sum(rows[i]['gap_mw'] for i in idx)),2))
    print(' flex half/double',red(a4(P,cap_scale=.5)[0]),red(a4(P,cap_scale=2)[0]))
    print(' bess low/high',red(a4(P,bp=500,be=2000)[0]),red(a4(P,bp=1500,be=4500)[0]))
    print(' solar -20',red(a4(P,solar_scale=.8)[0]))
    for e in [.75,.5,.25]:print(' guard',e,red(a4(P,cap_scale=e)[0]))
    for off in [.25,.5]:print(' offline',off,red(a4(P,offline=off)[0]))
    for fd in [.25,.5]:print(' false(cap scale)',fd,red(a4(P,cap_scale=1-fd)[0]))
    print(' offline25+false25',red(a4(P,cap_scale=.75,offline=.25)[0]))
    # residual pattern
    june=sum(a[i] for i,r in enumerate(rows) if r['month']==6);print(' june residual share',round(100*june/sum(a),2))
    for h in range(1,6):
        idx=[i for i,r in enumerate(rows) if r['hour']==h];print(' hour',h,round(100*(1-sum(a[i] for i in idx)/sum(rows[i]['gap_mw'] for i in idx)),2))
    idx=[i for i,r in enumerate(rows) if r['hour'] in [11,12,13]];print(' midday',round(100*(1-sum(a[i] for i in idx)/sum(rows[i]['gap_mw'] for i in idx)),2))
