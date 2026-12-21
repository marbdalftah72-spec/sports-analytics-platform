"""Markdown / text / HTML reporting."""
from __future__ import annotations
import html

def standings_markdown(rows, names=None):
    names=names or {}
    lines=["| # | Team | P | W | D | L | GF | GA | GD | Pts |",
           "|---|------|---|---|---|---|----|----|----|-----|"]
    for i,r in enumerate(rows,1):
        d=r.to_dict() if hasattr(r,"to_dict") else r
        lines.append(f"| {i} | {names.get(d['team_id'],d['team_id'])} | {d['played']} "
                     f"| {d['won']} | {d['drawn']} | {d['lost']} | {d['goals_for']} "
                     f"| {d['goals_against']} | {d['goal_difference']} | {d['points']} |")
    return "\n".join(lines)

def standings_text(rows, names=None):
    names=names or {}
    lines=[f"{'#':>3} {'Team':<24}{'P':>4}{'W':>4}{'D':>4}{'L':>4}{'GD':>5}{'Pts':>5}"]
    for i,r in enumerate(rows,1):
        d=r.to_dict() if hasattr(r,"to_dict") else r
        lines.append(f"{i:>3} {names.get(d['team_id'],d['team_id']):<24}"
                     f"{d['played']:>4}{d['won']:>4}{d['drawn']:>4}{d['lost']:>4}"
                     f"{d['goal_difference']:>5}{d['points']:>5}")
    return "\n".join(lines)

def league_report_markdown(title, rows, summary, names=None):
    return (f"# {title}\n\n## Standings\n\n{standings_markdown(rows,names)}\n\n"
            f"## Summary\n\n- Matches: {summary['matches']}\n"
            f"- Goals: {summary['goals']} ({summary['goals_per_match']} per match)\n"
            f"- Home wins: {summary['home_wins']} | Draws: {summary['draws']} "
            f"| Away wins: {summary['away_wins']}\n"
            f"- Both teams scored: {summary['btts']}\n"
            f"- Over 2.5 goals: {summary['over_2_5']}\n")

def league_report_html(title, rows, summary, names=None):
    names=names or {}
    trs=""
    for i,r in enumerate(rows,1):
        d=r.to_dict() if hasattr(r,"to_dict") else r
        trs+=(f"<tr><td>{i}</td><td>{html.escape(str(names.get(d['team_id'],d['team_id'])))}</td>"
              f"<td>{d['played']}</td><td>{d['points']}</td></tr>")
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<title>{html.escape(title)}</title></head><body>"
            f"<h1>{html.escape(title)}</h1>"
            f"<p>{summary['matches']} matches, {summary['goals']} goals "
            f"({summary['goals_per_match']} per match)</p>"
            f"<table><thead><tr><th>#</th><th>Team</th><th>P</th><th>Pts</th></tr></thead>"
            f"<tbody>{trs}</tbody></table></body></html>")

def prediction_text(pred):
    return (f"{pred.get('home_team_id','Home')} vs {pred.get('away_team_id','Away')}: "
            f"H {pred['home_win']:.1%} | D {pred['draw']:.1%} | A {pred['away_win']:.1%} "
            f"| xG {pred['home_xg']}-{pred['away_xg']} "
            f"| likely {pred['most_likely_score']}")
