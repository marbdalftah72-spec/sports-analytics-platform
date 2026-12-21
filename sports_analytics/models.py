"""Domain models: Team, Player, Match, MatchEvent, Season."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from .validation import (require_non_empty_str, require_non_negative_int,
                         require_iso_date, require_choice, require_distinct,
                         require_in_range)

POSITIONS = {"GK", "DF", "MF", "FW"}
EVENT_TYPES = {"goal", "penalty_goal", "own_goal", "yellow_card", "red_card",
               "substitution", "shot", "shot_on_target", "foul", "corner"}

@dataclass
class Team:
    id: str
    name: str
    league: str = ""
    country: str = ""
    founded: int | None = None
    stadium: str = ""
    def __post_init__(self):
        self.id = require_non_empty_str(self.id, "id")
        self.name = require_non_empty_str(self.name, "name")
        if self.founded is not None:
            require_in_range(self.founded, 1800, 2100, "founded")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Player:
    id: str
    name: str
    team_id: str
    position: str = "MF"
    age: int | None = None
    minutes: int = 0
    goals: int = 0
    assists: int = 0
    shots: int = 0
    shots_on_target: int = 0
    passes: int = 0
    passes_completed: int = 0
    tackles: int = 0
    yellow_cards: int = 0
    red_cards: int = 0
    def __post_init__(self):
        self.id = require_non_empty_str(self.id, "id")
        self.name = require_non_empty_str(self.name, "name")
        self.team_id = require_non_empty_str(self.team_id, "team_id")
        require_choice(self.position, POSITIONS, "position")
        for f in ("minutes","goals","assists","shots","shots_on_target","passes",
                  "passes_completed","tackles","yellow_cards","red_cards"):
            require_non_negative_int(getattr(self, f), f)
        if self.passes_completed > self.passes:
            from .exceptions import ValidationError
            raise ValidationError("passes_completed cannot exceed passes")
        if self.shots_on_target > self.shots:
            from .exceptions import ValidationError
            raise ValidationError("shots_on_target cannot exceed shots")
        if self.age is not None:
            require_in_range(self.age, 14, 60, "age")
    @property
    def goal_contributions(self): return self.goals + self.assists
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Match:
    id: str
    home_team_id: str
    away_team_id: str
    home_goals: int = 0
    away_goals: int = 0
    date: str = "2026-01-01"
    league: str = ""
    season: str = ""
    played: bool = True
    home_shots: int = 0
    away_shots: int = 0
    home_possession: float = 50.0
    def __post_init__(self):
        self.id = require_non_empty_str(self.id, "id")
        self.home_team_id = require_non_empty_str(self.home_team_id, "home_team_id")
        self.away_team_id = require_non_empty_str(self.away_team_id, "away_team_id")
        require_distinct(self.home_team_id, self.away_team_id, "home/away teams")
        require_non_negative_int(self.home_goals, "home_goals")
        require_non_negative_int(self.away_goals, "away_goals")
        require_non_negative_int(self.home_shots, "home_shots")
        require_non_negative_int(self.away_shots, "away_shots")
        require_in_range(self.home_possession, 0, 100, "home_possession")
        self.date = require_iso_date(self.date)
    @property
    def result(self) -> str:
        if self.home_goals > self.away_goals: return "H"
        if self.home_goals < self.away_goals: return "A"
        return "D"
    @property
    def total_goals(self): return self.home_goals + self.away_goals
    @property
    def goal_difference_home(self): return self.home_goals - self.away_goals
    def winner_id(self):
        return {"H": self.home_team_id, "A": self.away_team_id}.get(self.result)
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class MatchEvent:
    id: str
    match_id: str
    team_id: str
    type: str
    minute: int
    player_id: str = ""
    detail: str = ""
    def __post_init__(self):
        self.id = require_non_empty_str(self.id, "id")
        self.match_id = require_non_empty_str(self.match_id, "match_id")
        self.team_id = require_non_empty_str(self.team_id, "team_id")
        require_choice(self.type, EVENT_TYPES, "type")
        require_in_range(self.minute, 0, 130, "minute")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Season:
    id: str
    name: str
    league: str = ""
    start_date: str = "2026-08-01"
    end_date: str = "2027-05-31"
    team_ids: list = field(default_factory=list)
    def __post_init__(self):
        self.id = require_non_empty_str(self.id, "id")
        self.name = require_non_empty_str(self.name, "name")
        self.start_date = require_iso_date(self.start_date, "start_date")
        self.end_date = require_iso_date(self.end_date, "end_date")
        if self.end_date < self.start_date:
            from .exceptions import ValidationError
            raise ValidationError("end_date must be on/after start_date")
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})
