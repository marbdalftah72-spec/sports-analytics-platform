"""API-like facade: dict in / dict out, mirroring REST resources.

Embed behind any framework, e.g. map GET /standings -> api.standings().
Errors raise typed exceptions; ``handle`` converts them to status dicts.
"""
from __future__ import annotations
from .config import DEFAULT_CONFIG
from .exceptions import ValidationError, NotFoundError, DuplicateError
from .models import Team, Player, Match, MatchEvent, Season
from .repository import Repository
from .storage import JsonStore
from .analytics import compute_standings, goals_summary, team_form
from .rankings import compute_elo, power_rankings
from .predictions import predict_match, predict_from_xg
from .players import player_metrics, composite_rating, leaderboard
from .teams import team_profile, head_to_head
from .matches import match_summary
from . import events as events_mod
from .reporting import league_report_markdown, league_report_html
from .exporters import standings_csv, rows_to_csv
from .importers import import_teams_csv, import_matches_csv, import_players_csv

class SportsAnalyticsAPI:
    def __init__(self, repository=None, config=DEFAULT_CONFIG, db_path=None):
        self.config=config
        self.repo=repository or Repository(JsonStore(db_path) if db_path else None)

    # --- CRUD ---
    def create_team(self, payload): return self.repo.add_team(Team.from_dict(payload)).to_dict()
    def get_team(self, team_id): return self.repo.get_team(team_id).to_dict()
    def list_teams(self): return [t.to_dict() for t in self.repo.list_teams()]
    def delete_team(self, team_id): self.repo.delete_team(team_id); return {"deleted":team_id}
    def create_player(self, payload): return self.repo.add_player(Player.from_dict(payload)).to_dict()
    def get_player(self, player_id):
        p=self.repo.get_player(player_id)
        d=p.to_dict(); d["metrics"]=player_metrics(p); d["rating"]=composite_rating(p); return d
    def list_players(self, team_id=None): return [p.to_dict() for p in self.repo.list_players(team_id)]
    def record_match(self, payload): return self.repo.add_match(Match.from_dict(payload)).to_dict()
    def get_match(self, match_id):
        m=self.repo.get_match(match_id)
        names={t.id:t.name for t in self.repo.list_teams()}
        return match_summary(m,names.get(m.home_team_id,""),names.get(m.away_team_id,""))
    def list_matches(self, team_id=None):
        return [m.to_dict() for m in self.repo.list_matches(team_id)]
    def record_event(self, payload): return self.repo.add_event(MatchEvent.from_dict(payload)).to_dict()
    def create_season(self, payload): return self.repo.add_season(Season.from_dict(payload)).to_dict()

    # --- analytics ---
    def _ids(self): return [t.id for t in self.repo.list_teams()]
    def _matches(self): return self.repo.list_matches()
    def standings(self):
        names={t.id:t.name for t in self.repo.list_teams()}
        rows=[]
        for i,r in enumerate(compute_standings(self._ids(),self._matches(),self.config),1):
            d=r.to_dict(); d["position"]=i; d["name"]=names.get(r.team_id,r.team_id)
            d["form"]=team_form(r.team_id,self._matches(),5); rows.append(d)
        return rows
    def summary(self): return goals_summary(self._matches())
    def elo_ratings(self):
        ratings,_=compute_elo(self._ids(),self._matches(),self.config)
        return [{"team_id":k,"elo":round(v,2)} for k,v in
                sorted(ratings.items(),key=lambda kv:-kv[1])]
    def power_rankings(self): return power_rankings(self._ids(),self._matches(),self.config)
    def predict_match(self, home_id, away_id):
        self.repo.get_team(home_id); self.repo.get_team(away_id)
        return predict_match(home_id,away_id,self._ids(),self._matches(),self.config)
    def predict_from_xg(self, home_xg, away_xg):
        return predict_from_xg(float(home_xg),float(away_xg),self.config)
    def team_profile(self, team_id):
        team=self.repo.get_team(team_id)
        return team_profile(team,self._ids(),self._matches(),
                            self.repo.list_players(team_id),self.config)
    def head_to_head(self, a, b):
        self.repo.get_team(a); self.repo.get_team(b)
        return head_to_head(a,b,self._matches())
    def player_leaderboard(self, metric="goals", limit=10, min_minutes=None):
        return leaderboard(self.repo.list_players(),metric,limit,self.config,min_minutes)
    def event_analysis(self, match_id=None):
        ev=self.repo.list_events(match_id)
        return {"counts":events_mod.event_counts(ev),
                "goals_by_bucket":events_mod.goals_by_bucket(ev),
                "goals_by_team":events_mod.goals_by_team(ev),
                "discipline":events_mod.discipline(ev)}

    # --- reporting / IO ---
    def report_markdown(self, title="League Report"):
        names={t.id:t.name for t in self.repo.list_teams()}
        return league_report_markdown(title,compute_standings(self._ids(),self._matches(),self.config),
                                      self.summary(),names)
    def report_html(self, title="League Report"):
        names={t.id:t.name for t in self.repo.list_teams()}
        return league_report_html(title,compute_standings(self._ids(),self._matches(),self.config),
                                  self.summary(),names)
    def export_standings_csv(self):
        return standings_csv(compute_standings(self._ids(),self._matches(),self.config))
    def export_teams_csv(self): return rows_to_csv(self.list_teams())
    def import_teams_csv(self, text):
        objs,errors=import_teams_csv(text)
        for o in objs: self.repo.add_team(o,replace=True)
        return {"imported":len(objs),"errors":errors}
    def import_matches_csv(self, text):
        objs,errors=import_matches_csv(text)
        imported=0
        for o in objs:
            try: self.repo.add_match(o,replace=True); imported+=1
            except Exception as e: errors.append({"error":str(e)})
        return {"imported":imported,"errors":errors}
    def import_players_csv(self, text):
        objs,errors=import_players_csv(text)
        imported=0
        for o in objs:
            try: self.repo.add_player(o,replace=True); imported+=1
            except Exception as e: errors.append({"error":str(e)})
        return {"imported":imported,"errors":errors}
    def save(self): self.repo.save(); return {"saved":True,"counts":self.repo.counts()}
    def counts(self): return self.repo.counts()

    # --- router ---
    def handle(self, method, path, payload=None):
        """Tiny REST-style dispatcher returning (status, body)."""
        payload=payload or {}
        parts=[p for p in path.split("/") if p]
        try:
            if method=="GET" and parts==["teams"]: return 200,self.list_teams()
            if method=="POST" and parts==["teams"]: return 201,self.create_team(payload)
            if method=="GET" and len(parts)==2 and parts[0]=="teams": return 200,self.get_team(parts[1])
            if method=="GET" and len(parts)==3 and parts[0]=="teams" and parts[2]=="profile":
                return 200,self.team_profile(parts[1])
            if method=="POST" and parts==["players"]: return 201,self.create_player(payload)
            if method=="GET" and parts==["players"]: return 200,self.list_players()
            if method=="POST" and parts==["matches"]: return 201,self.record_match(payload)
            if method=="GET" and parts==["matches"]: return 200,self.list_matches()
            if method=="GET" and parts==["standings"]: return 200,self.standings()
            if method=="GET" and parts==["summary"]: return 200,self.summary()
            if method=="GET" and parts==["elo"]: return 200,self.elo_ratings()
            if method=="GET" and parts==["power-rankings"]: return 200,self.power_rankings()
            if method=="POST" and parts==["predict"]:
                return 200,self.predict_match(payload["home_team_id"],payload["away_team_id"])
            if method=="GET" and parts==["leaderboard"]:
                return 200,self.player_leaderboard(payload.get("metric","goals"))
            return 404,{"error":f"no route {method} {path}"}
        except NotFoundError as e: return 404,{"error":str(e)}
        except DuplicateError as e: return 409,{"error":str(e)}
        except (ValidationError,ValueError,KeyError) as e: return 400,{"error":str(e)}
