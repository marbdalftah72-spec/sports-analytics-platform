# Architecture

Layers, bottom-up (each layer only depends on layers below it):

1. **Foundations** — `exceptions`, `config`, `utils`, `validation`.
2. **Domain** — `models` (Team/Player/Match/MatchEvent/Season dataclasses,
   validated in `__post_init__`, dict round-trip).
3. **Persistence** — `storage.JsonStore` (atomic temp-file + rename) and
   `repository.Repository` (in-memory collections, referential checks:
   players/matches/events must reference existing teams/matches).
4. **Analytics engines** — `statistics`, `analytics` (standings/form/
   splits/streaks), `rankings` (Elo, power rankings), `predictions`
   (Poisson), `players` (per-90, rating, leaderboards), `teams`
   (profiles, head-to-head), `matches`, `events`.
5. **IO** — `importers` (CSV/JSON with per-row errors), `exporters`,
   `reporting` (Markdown/text/HTML).
6. **Interfaces** — `api.SportsAnalyticsAPI` (dict-in/dict-out facade +
   REST-style `handle(method, path, payload)` dispatcher) and `cli`
   (argparse). `seed` builds a deterministic demo dataset.

No third-party dependencies; Python 3.10+ standard library only.
State is explicit: engines are pure functions over model lists, so they
are trivially testable and reusable outside the repository.
