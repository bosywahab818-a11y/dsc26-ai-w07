"""Population Stability Index and a drift report."""
from __future__ import annotations
import numpy as np

def psi(reference, current, n_bins: int = 10, eps: float = 1e-4) -> float:
    ref=np.asarray(reference,dtype=float).reshape(-1); cur=np.asarray(current,dtype=float).reshape(-1)
    ref=ref[~np.isnan(ref)]; cur=cur[~np.isnan(cur)]
    if not ref.size or not cur.size: raise ValueError("both samples need non-missing values")
    if n_bins < 1 or eps <= 0: raise ValueError("n_bins and eps must be positive")
    edges=np.unique(np.quantile(ref,np.linspace(0,1,n_bins+1))[1:-1])
    rb=np.searchsorted(edges,ref,side="right"); cb=np.searchsorted(edges,cur,side="right")
    size=len(edges)+1
    r=np.maximum(np.bincount(rb,minlength=size)/ref.size,eps)
    c=np.maximum(np.bincount(cb,minlength=size)/cur.size,eps)
    return float(np.sum((c-r)*np.log(c/r)))

def categorical_psi(reference, current, eps: float = 1e-4) -> float:
    def clean(values):
        out=[]
        for x in values:
            try:
                missing=x is None or bool(np.asarray(x != x).item())
            except (TypeError,ValueError): missing=x is None
            if not missing: out.append(str(x))
        return out
    ref=clean(reference); cur=clean(current)
    if not ref or not cur: raise ValueError("both samples need non-missing values")
    if eps <= 0: raise ValueError("eps must be positive")
    cats=sorted(set(ref)|set(cur))
    r=np.maximum(np.array([ref.count(x)/len(ref) for x in cats]),eps)
    c=np.maximum(np.array([cur.count(x)/len(cur) for x in cats]),eps)
    return float(np.sum((c-r)*np.log(c/r)))

def drift_report(ref_df, cur_df, numeric: list[str], categorical: list[str], threshold: float=0.2) -> dict:
    result={}
    for col in [*numeric,*categorical]:
        a=ref_df[col]; b=cur_df[col]
        mr=float(a.isna().mean()); mc=float(b.isna().mean())
        score=psi(a,b) if col in numeric else categorical_psi(a,b)
        result[col]={"psi":float(score),"missing_rate_ref":mr,"missing_rate_cur":mc,
                     "drifted":bool(score>=threshold or abs(mc-mr)>=0.1)}
    return {"columns":result,"drifted_columns":sorted(k for k,v in result.items() if v["drifted"])}
