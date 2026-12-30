import sys,io,contextlib
sys.path.insert(0,'/home/hatch/workspace/etfg-2027')
with contextlib.redirect_stdout(io.StringIO()):
    import chronological_solar_run as m
from collections import defaultdict

def flex_commit(P,residual,surplus,cap_scale=1,adv=0):
    residual=residual[:]; surplus=surplus[:]; info={}
    by=defaultdict(list)
    for i,r in enumerate(m.rows): by[r['datetime'][:10]].append(i)
    for load0 in m.LOADS:
        load=dict(load0); load['cap']=load0['cap']*cap_scale
        commit_tot=benefit_tot=0
        for idxs in by.values():
            if m.rows[idxs[0]]['month'] not in load['months']: continue
            er={}; es={}
            for i in idxs:
                s=P*m.rows[i]['solar_per_kwp']; er[i]=max(0,m.EXP[i]-s); es[i]=max(0,s-m.EXP[i])
            budget=load['cap']*len(load['target']); sched=defaultdict(float); plan=[]
            origins=[i for i in idxs if m.rows[i]['hour'] in load['origin']]
            targets=[j for j in idxs if m.rows[j]['hour'] in load['target']]
            for i in sorted(origins,key=lambda i:-er[i]):
                need=min(er[i],load['cap'],budget)
                for j in sorted(targets,key=lambda j:abs(m.rows[j]['hour']-m.rows[i]['hour'])):
                    take=min(need,es[j]-sched[j],load['cap']-sched[j],budget)
                    if take<=0: continue
                    plan.append((i,j,take)); sched[j]+=take; need-=take; budget-=take
                    if need<=0 or budget<=0: break
            used=defaultdict(float)
            for i,j,take in plan:
                commit=min(take,surplus[j],load['cap']-used[j])
                if commit<=0: continue
                good=(1-adv)*commit; bad=adv*commit
                surplus[j]-=good; used[j]+=commit
                benefit=min(good*(1-load['rebound']),residual[i])
                residual[i]-=benefit; residual[i]+=bad
                commit_tot+=good; benefit_tot+=benefit
        info[load['name']]=dict(commit_gwh=round(commit_tot/1000,3),benefit_gwh=round(benefit_tot/1000,3))
    return residual,surplus,info

def a4(P,cap_scale=1,bp=1000,be=4000,solar_scale=1,offline=0,adv=0):
    Pe=P*(1-offline)*solar_scale
    r0,s0=m.base(Pe)
    rf,sf,info=flex_commit(Pe,r0,s0,cap_scale,adv)
    a,_=m.storage(rf,sf,bp,be)
    return a,info
