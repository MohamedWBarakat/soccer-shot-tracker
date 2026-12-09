# Explain a practice session

The earlier parser validated dates but discarded them before summarisation. Shot now preserves session, drill, foot, outcome and optional coordinates. Legacy CSV input remains supported.

- shots.py: read_shots preserves dates; add_shot writes atomically; summarize accepts session and drill filters.
- wilson explains why a small perfect sample should not look certain.
- server.py: grouped keeps sessions, drills, feet and distance bands separate.
- web/app.js: a pitch tap becomes metres relative to goal centre; the server checks that the distance agrees.
- The demo is read-only. The personal file has a separate path.

Demonstrate two matched sessions, an unmatched drill and a very small sample. Use real observed practices before claiming personal improvement. Atomic replacement protects a single write; the local server lock coordinates requests within one process, not independent command-line writers.
