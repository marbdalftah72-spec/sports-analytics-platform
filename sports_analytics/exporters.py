"""CSV / JSON export."""
from __future__ import annotations
import csv, io, json

def to_json(data, indent=2):
    return json.dumps(data, indent=indent, ensure_ascii=False, sort_keys=True)

def rows_to_csv(rows, fieldnames=None):
    rows=list(rows)
    if not rows: return ""
    fields=fieldnames or list(rows[0].keys())
    buf=io.StringIO()
    writer=csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for r in rows: writer.writerow(r)
    return buf.getvalue()

def standings_csv(rows):
    return rows_to_csv([r.to_dict() if hasattr(r,"to_dict") else r for r in rows])

def write_text(path, text):
    from pathlib import Path
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(text,encoding="utf-8"); return str(p)
