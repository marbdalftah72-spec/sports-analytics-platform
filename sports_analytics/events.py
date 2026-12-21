"""Match-event stream aggregation."""
from __future__ import annotations
from collections import Counter

BUCKETS=[(0,15),(16,30),(31,45),(46,60),(61,75),(76,130)]
BUCKET_LABELS=["0-15","16-30","31-45","46-60","61-75","76+"]

def bucket_for(minute):
    for (lo,hi),label in zip(BUCKETS,BUCKET_LABELS):
        if lo<=minute<=hi: return label
    return "76+"

def event_counts(events):
    return dict(Counter(e.type for e in events))

def goals_by_bucket(events):
    counts={label:0 for label in BUCKET_LABELS}
    for e in events:
        if e.type in ("goal","penalty_goal","own_goal"):
            counts[bucket_for(e.minute)]+=1
    return counts

def goals_by_team(events):
    return dict(Counter(e.team_id for e in events
                        if e.type in ("goal","penalty_goal")))

def discipline(events):
    out={}
    for e in events:
        if e.type in ("yellow_card","red_card"):
            row=out.setdefault(e.team_id,{"yellow":0,"red":0,"points":0})
            if e.type=="yellow_card": row["yellow"]+=1; row["points"]+=1
            else: row["red"]+=1; row["points"]+=3
    return out

def momentum_windows(events, window=15):
    """Event counts per sliding window start minute."""
    if window<=0: raise ValueError("window positive")
    if not events: return {}
    max_min=max(e.minute for e in events)
    out={}
    start=0
    while start<=max_min:
        out[start]=sum(1 for e in events if start<=e.minute<start+window)
        start+=window
    return out

def late_goals(events, after=75):
    return [e for e in events if e.type in ("goal","penalty_goal") and e.minute>after]
