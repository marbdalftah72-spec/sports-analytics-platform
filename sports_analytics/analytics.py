"""Standings, form, splits, streaks."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from .config import DEFAULT_CONFIG

@dataclass
class StandingRow:
    team_id: str; played: int=0; won: int=0; drawn: int=0; lost: int=0
    goals_for: int=0; goals_against: int=0; points: int=0
    @property
    def goal_difference(self): return self.goals_for - self.goals_against
    @property
    def points_per_game(self): return self.points/self.played if self.played else 0.0
    def to_dict(self):
        d=asdict(self); d["goal_difference"]=self.goal_difference
        d["points_per_game"]=round(self.points_per_game,4); return d

def compute_standings(team_ids, matches, config=DEFAULT_CONFIG):
    rows={tid: StandingRow(tid) for tid in team_ids}
    for m in matches:
        if not m.played: continue
        h,a=rows.get(m.home_team_id),rows.get(m.away_team_id)
        if h is None or a is None: continue
        for row,gf,ga in ((h,m.home_goals,m.away_goals),(a,m.away_goals,m.home_goals)):
            row.played+=1; row.goals_for+=gf; row.goals_against+=ga
        if m.result=="H":
            h.won+=1; a.lost+=1; h.points+=config.points_win
        elif m.result=="A":
            a.won+=1; h.lost+=1; a.points+=config.points_win
        else:
            h.drawn+=1; a.drawn+=1
            h.points+=config.points_draw; a.points+=config.points_draw
    return sorted(rows.values(),
                  key=lambda r:(-r.points,-r.goal_difference,-r.goals_for,r.team_id))

def team_form(team_id, matches, n=5):
    """Most recent last: list like ['W','D','L'] chronological."""
    out=[]
    for m in sorted([m for m in matches if m.played], key=lambda m:(m.date,m.id)):
        if team_id not in (m.home_team_id,m.away_team_id): continue
        if m.result=="D": out.append("D")
        elif m.winner_id()==team_id: out.append("W")
        else: out.append("L")
    return out[-n:] if n else out

def form_points(form, config=DEFAULT_CONFIG):
    return sum(config.points_win if r=="W" else config.points_draw if r=="D" else 0
               for r in form)

def home_away_split(team_id, matches, config=DEFAULT_CONFIG):
    def blank(): return {"played":0,"won":0,"drawn":0,"lost":0,"gf":0,"ga":0,"points":0}
    split={"home":blank(),"away":blank()}
    for m in matches:
        if not m.played or team_id not in (m.home_team_id,m.away_team_id): continue
        home = m.home_team_id==team_id
        s=split["home" if home else "away"]
        gf,ga=(m.home_goals,m.away_goals) if home else (m.away_goals,m.home_goals)
        s["played"]+=1; s["gf"]+=gf; s["ga"]+=ga
        if gf>ga: s["won"]+=1; s["points"]+=config.points_win
        elif gf<ga: s["lost"]+=1
        else: s["drawn"]+=1; s["points"]+=config.points_draw
    return split

def current_streak(team_id, matches):
    form=team_form(team_id,matches,n=0)
    if not form: return (None,0)
    last=form[-1]; count=0
    for r in reversed(form):
        if r==last: count+=1
        else: break
    return (last,count)

def unbeaten_run(team_id, matches):
    count=0
    for r in reversed(team_form(team_id,matches,n=0)):
        if r=="L": break
        count+=1
    return count

def goals_summary(matches):
    played=[m for m in matches if m.played]
    if not played: return {"matches":0,"goals":0,"goals_per_match":0.0,
                           "home_wins":0,"draws":0,"away_wins":0,"btts":0,"over_2_5":0}
    return {"matches":len(played),
            "goals":sum(m.total_goals for m in played),
            "goals_per_match":round(sum(m.total_goals for m in played)/len(played),4),
            "home_wins":sum(m.result=="H" for m in played),
            "draws":sum(m.result=="D" for m in played),
            "away_wins":sum(m.result=="A" for m in played),
            "btts":sum(m.home_goals>0 and m.away_goals>0 for m in played),
            "over_2_5":sum(m.total_goals>2 for m in played)}

def clean_sheets(team_id, matches):
    n=0
    for m in matches:
        if not m.played: continue
        if m.home_team_id==team_id and m.away_goals==0: n+=1
        if m.away_team_id==team_id and m.home_goals==0: n+=1
    return n
