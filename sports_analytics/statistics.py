"""Descriptive statistics (stdlib math only)."""
from __future__ import annotations
import math
from .exceptions import InsufficientDataError

def _check(xs, n=1):
    xs = [float(x) for x in xs]
    if len(xs) < n:
        raise InsufficientDataError(f"need at least {n} values")
    return xs

def mean(xs): xs=_check(xs); return sum(xs)/len(xs)
def median(xs):
    xs=sorted(_check(xs)); m=len(xs)//2
    return xs[m] if len(xs)%2 else (xs[m-1]+xs[m])/2
def mode(xs):
    xs=_check(xs); counts={}
    for x in xs: counts[x]=counts.get(x,0)+1
    return max(counts, key=lambda k:(counts[k],-k))
def variance(xs, sample=False):
    xs=_check(xs, 2 if sample else 1); mu=mean(xs)
    return sum((x-mu)**2 for x in xs)/(len(xs)-1 if sample else len(xs))
def stdev(xs, sample=False): return math.sqrt(variance(xs, sample))
def percentile(xs, p):
    if not 0 <= p <= 100: raise ValueError("p in [0,100]")
    xs=sorted(_check(xs))
    if len(xs)==1: return xs[0]
    rank=p/100*(len(xs)-1); lo=math.floor(rank); hi=math.ceil(rank)
    if lo==hi: return xs[int(rank)]
    return xs[lo]+(xs[hi]-xs[lo])*(rank-lo)
def quartiles(xs): return (percentile(xs,25), percentile(xs,50), percentile(xs,75))
def iqr(xs): q1,_,q3=quartiles(xs); return q3-q1
def zscores(xs):
    xs=_check(xs); mu,sd=mean(xs),stdev(xs)
    return [0.0]*len(xs) if sd==0 else [(x-mu)/sd for x in xs]
def normalize(xs):
    xs=_check(xs); lo,hi=min(xs),max(xs)
    return [0.0]*len(xs) if hi==lo else [(x-lo)/(hi-lo) for x in xs]
def pearson(xs, ys):
    xs,ys=_check(xs,2),_check(ys,2)
    if len(xs)!=len(ys): raise ValueError("lengths differ")
    mx,my=mean(xs),mean(ys)
    num=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    den=math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
    return 0.0 if den==0 else num/den
def rolling_average(xs, window):
    xs=_check(xs)
    if window<=0: raise ValueError("window positive")
    return [mean(xs[max(0,i-window+1):i+1]) for i in range(len(xs))]
def weighted_mean(values, weights):
    if len(values)!=len(weights) or not values: raise ValueError("bad lengths")
    if sum(weights)==0: raise ValueError("weights sum to zero")
    return sum(v*w for v,w in zip(values,weights))/sum(weights)
def summary(xs):
    xs=_check(xs)
    return {"count":len(xs),"mean":mean(xs),"median":median(xs),"min":min(xs),
            "max":max(xs),"stdev":stdev(xs),"q1":percentile(xs,25),
            "q3":percentile(xs,75),"range":max(xs)-min(xs)}
