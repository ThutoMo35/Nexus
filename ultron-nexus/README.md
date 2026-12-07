# ULTRON NEXUS

Independent local-first cognitive computing platform foundation.

This project is kept separate from NEXUS: WORLDSTATE in the parent repository and from the private ULTRON-JARVIS repository. The private `nexus/v2.0.0` branch is not modified.

## Status

Initial modular foundation. The full enterprise architecture remains a staged roadmap, not an implemented claim.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
nexus doctor
pytest
```

## Included

- Modular runtime and capability registry
- Recommendation Intelligence Engine (NEXUS-RI)
- Health checks and CLI
- Unit and smoke tests
- CI workflow

See `docs/ARCHITECTURE.md` and `docs/ROADMAP.md`.
