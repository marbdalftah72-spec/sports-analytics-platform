"""Sports Analytics Platform — stdlib-only sports data & analytics."""
from .api import SportsAnalyticsAPI
from .models import Team, Player, Match, MatchEvent, Season
from .repository import Repository
from .config import Config, DEFAULT_CONFIG
from .exceptions import (SportsAnalyticsError, ValidationError, NotFoundError,
                         DuplicateError, StorageError, InsufficientDataError)
from .seed import build_demo_repository

__version__ = "1.0.0"
__all__ = ["SportsAnalyticsAPI","Team","Player","Match","MatchEvent","Season",
           "Repository","Config","DEFAULT_CONFIG","build_demo_repository",
           "SportsAnalyticsError","ValidationError","NotFoundError",
           "DuplicateError","StorageError","InsufficientDataError","__version__"]
