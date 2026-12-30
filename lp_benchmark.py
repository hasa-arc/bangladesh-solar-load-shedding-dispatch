import sys,io,contextlib,json
sys.path.insert(0,'/home/hatch/workspace/etfg-2027')
with contextlib.redirect_stdout(io.StringIO()):
    import chronological_solar_run as m
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
from collections import defaultdict

def lp(P):
    rows=m.rows; N=len(rows)
    gap=np.array([r['gap_mw'] for r in rows]); sol=np.array([P*r['solar_per_kwp'] for r in rows])
    surplus=np.maximum(0,sol-gap)
    # var layout R,C,D,E each N; then flex commit/benefit dicts
    commit_id={}; benefit_id={}; n=4*N
    for li,load in enumerate(m.LOADS):
        for i,r in enumerate(rows):
            if r['month'] in load['months'] and r['hour'] in load['target']:
                commit_id[(li,i)]=n; n+=1
            if r['month'] in load['months'] and r['hour'] in load['origin']:
                benefit_id[(li,i)]=n; n+=1
    c=np.zeros(n); c[:N]=1
    bounds=[(0,None)]*N+[(0,1000)]*N+[(0,1000)]*N+[(0,4000)]*N
    for (li,i),v in commit_id.items(): bounds.append((0,m.LOADS[li]['cap']))
    for (li,i),v in benefit_id.items(): bounds.append((0,m.LOADS[li]['cap']*(1-m.LOADS[li]['rebound'])))
    # constraints list (row dict, ub) A_ub x <= b ; equality for SoC
    Arows=[]; b=[]
    # R + D + benefit >= gap-sol  -> -R-D-benefit <= sol-gap
    for i in range(N):
        d={i:-1.0,2*N+i:-1.0}
        for li in range(3):
            if (li,i) in benefit_id: d[benefit_id[(li,i)]]=-1.0
        Arows.append(d); b.append(sol[i]-gap[i])
    # C + commit <= surplus
    for i in range(N):
        d={N+i:1.0}
        for li in range(3):
            if (li,i) in commit_id: d[commit_id[(li,i)]]=1.0
        Arows.append(d); b.append(surplus[i])
    # daily flex: benefit <= (1-reb) commit ; commit total <= cap*ntarget
    by=defaultdict(list)
    for i,r in enumerate(rows): by[r['datetime'][:10]].append(i)
    for li,load in enumerate(m.LOADS):
        for idxs in by.values():
            if rows[idxs[0]]['month'] not in load['months']: continue
            d={}
            for i in idxs:
                if (li,i) in benefit_id: d[benefit_id[(li,i)]]=1.0
                if (li,i) in commit_id: d[commit_id[(li,i)]]=-(1-load['rebound'])
            if d: Arows.append(d); b.append(0.0)
            d2={commit_id[(li,i)]:1.0 for i in idxs if (li,i) in commit_id}
            if d2: Arows.append(d2); b.append(load['cap']*len(load['target']))
    A=lil_matrix((len(Arows),n))
    for ri,d in enumerate(Arows):
        for k,v in d.items(): A[ri,k]=v
    # SoC equality E_i - E_{i-1} - ec C_i + D_i/ed = 0 (E_-1=400)
    ec=ed=0.85**0.5
    Aeq=lil_matrix((N,n)); beq=np.zeros(N)
    for i in range(N):
        Aeq[i,3*N+i]=1; Aeq[i,N+i]=-ec; Aeq[i,2*N+i]=1/ed
        if i==0: beq[i]=400
        else: Aeq[i,3*N+i-1]=-1
    res=linprog(c,A_ub=A.tocsr(),b_ub=np.array(b),A_eq=Aeq.tocsr(),b_eq=beq,bounds=bounds,method='highs')
    assert res.success,res.message
    resid=res.fun
    return dict(fleet=P,lp_reduction=round(100*(1-resid/m.total),2),lp_residual_gwh=round(resid/1000,3))

out=[lp(P) for P in [576,1000,2000,3000,4000,5500]]
print(out)
json.dump(out,open('/home/hatch/workspace/etfg-2027/lp_benchmark_results.json','w'),indent=2)
