"""Repository: in-memory collections with optional JSON persistence."""
from __future__ import annotations
from .models import Team, Player, Match, MatchEvent, Season
from .exceptions import DuplicateError, NotFoundError
from .storage import JsonStore

_KINDS = {"teams": Team, "players": Player, "matches": Match,
          "events": MatchEvent, "seasons": Season}

class Repository:
    def __init__(self, store: JsonStore | None = None):
        self.store = store
        self.data = {k: {} for k in _KINDS}
        if store is not None:
            self.load()

    def _add(self, kind, obj, replace=False):
        if obj.id in self.data[kind] and not replace:
            raise DuplicateError(f"{kind[:-1]} {obj.id} already exists")
        self.data[kind][obj.id] = obj
        return obj
    def _get(self, kind, oid):
        try: return self.data[kind][oid]
        except KeyError: raise NotFoundError(f"{kind[:-1]} {oid} not found") from None
    def _list(self, kind): return list(self.data[kind].values())
    def _delete(self, kind, oid):
        self._get(kind, oid); del self.data[kind][oid]

    # teams
    def add_team(self, t, replace=False): return self._add("teams", t, replace)
    def get_team(self, i): return self._get("teams", i)
    def list_teams(self): return self._list("teams")
    def delete_team(self, i): self._delete("teams", i)
    # players
    def add_player(self, p, replace=False):
        self.get_team(p.team_id); return self._add("players", p, replace)
    def get_player(self, i): return self._get("players", i)
    def list_players(self, team_id=None):
        ps = self._list("players")
        return [p for p in ps if team_id is None or p.team_id == team_id]
    def delete_player(self, i): self._delete("players", i)
    # matches
    def add_match(self, m, replace=False):
        self.get_team(m.home_team_id); self.get_team(m.away_team_id)
        return self._add("matches", m, replace)
    def get_match(self, i): return self._get("matches", i)
    def list_matches(self, team_id=None, played_only=False):
        ms = sorted(self._list("matches"), key=lambda m: (m.date, m.id))
        if played_only: ms = [m for m in ms if m.played]
        if team_id: ms = [m for m in ms if team_id in (m.home_team_id, m.away_team_id)]
        return ms
    def delete_match(self, i): self._delete("matches", i)
    # events / seasons
    def add_event(self, e, replace=False):
        self.get_match(e.match_id); return self._add("events", e, replace)
    def list_events(self, match_id=None):
        ev = sorted(self._list("events"), key=lambda e: e.minute)
        return [e for e in ev if match_id is None or e.match_id == match_id]
    def add_season(self, s, replace=False): return self._add("seasons", s, replace)
    def list_seasons(self): return self._list("seasons")

    def counts(self): return {k: len(v) for k, v in self.data.items()}
    def to_dict(self):
        return {k: [o.to_dict() for o in v.values()] for k, v in self.data.items()}
    def load_dict(self, raw: dict):
        self.data = {k: {} for k in _KINDS}
        for kind, cls in _KINDS.items():
            for row in raw.get(kind, []):
                obj = cls.from_dict(row)
                self.data[kind][obj.id] = obj
        return self
    def save(self):
        if self.store is None: raise NotFoundError("no store configured")
        self.store.save(self.to_dict())
    def load(self):
        if self.store is not None:
            raw = self.store.load()
            if raw: self.load_dict(raw)
        return self
