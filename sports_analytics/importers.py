"""CSV / JSON import with per-row error reporting."""
from __future__ import annotations
import csv, io, json
from .models import Team, Player, Match

_INT_FIELDS={"founded","age","minutes","goals","assists","shots","shots_on_target",
             "passes","passes_completed","tackles","yellow_cards","red_cards",
             "home_goals","away_goals","home_shots","away_shots"}
_FLOAT_FIELDS={"home_possession"}
_BOOL_FIELDS={"played"}

def _coerce(row):
    out={}
    for k,v in row.items():
        if v is None or v=="": continue
        if k in _INT_FIELDS: out[k]=int(v)
        elif k in _FLOAT_FIELDS: out[k]=float(v)
        elif k in _BOOL_FIELDS: out[k]=str(v).lower() in ("1","true","yes")
        else: out[k]=v
    return out

def _import_csv(text, cls):
    objects,errors=[],[]
    for i,row in enumerate(csv.DictReader(io.StringIO(text)),2):
        try: objects.append(cls.from_dict(_coerce(row)))
        except Exception as e: errors.append({"line":i,"error":str(e)})
    return objects,errors

def import_teams_csv(text): return _import_csv(text,Team)
def import_players_csv(text): return _import_csv(text,Player)
def import_matches_csv(text): return _import_csv(text,Match)

def import_json(text):
    data=json.loads(text)
    if not isinstance(data,dict): raise ValueError("expected JSON object")
    return data
