"""Configuration with environment overrides (no secrets)."""
from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    points_win: int = 3
    points_draw: int = 1
    elo_start: float = 1500.0
    elo_k: float = 32.0
    home_advantage_elo: float = 60.0
    league_avg_goals: float = 1.35  # per team per match
    max_goals_matrix: int = 10
    min_minutes_leaderboard: int = 450

    @classmethod
    def from_env(cls, prefix: str = "SPORTS_") -> "Config":
        kw = {}
        for f in cls.__dataclass_fields__:
            raw = os.environ.get(prefix + f.upper())
            if raw is not None:
                typ = cls.__dataclass_fields__[f].type
                kw[f] = float(raw) if typ in (float, "float") else int(raw)
        return cls(**kw)

DEFAULT_CONFIG = Config()
