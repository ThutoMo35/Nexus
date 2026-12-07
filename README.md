# NEXUS: WORLDSTATE

An original, expandable open-world sandbox game prototype and platform foundation.

## Project status

This repository contains the initial playable browser prototype and a FastAPI backend foundation. It is an early-stage project, not a finished AAA or globally persistent multiplayer game.

## Current prototype

- 2D top-down browser world with player movement
- Drivable vehicles and NPC citizens
- Public-service and mission prototypes
- Procedural map foundations and minimap
- Scene proposal interface and basic social controls
- FastAPI backend with profiles, relationships, scene proposals and wallet-address registration
- Server-side 100-day eligibility baseline; token rewards and money movement are disabled
- Tests, Docker configuration and GitHub Actions workflows

## Run the browser prototype

From the repository root:

```bash
python -m http.server 8000 --directory public
```

Open http://localhost:8000.

On Windows, you can also use `RUN_GAME_WINDOWS.bat`.

## Run the API

Create and activate a Python virtual environment, then:

```bash
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8001
```

See `.env.example` and the documentation in `docs/` before configuring deployment.

## Roadmap

The longer-term vision includes larger persistent worlds, online multiplayer, richer citizen and government simulations, creator-submitted scenes, social systems, and optional digital-asset integrations. These are roadmap goals, not claims of currently implemented functionality. Multiplayer infrastructure, payment rails, crypto assets, play-to-earn, platform certification, and legal compliance require separate engineering, security, and jurisdiction-specific review.

## Project independence and intellectual property

NEXUS: WORLDSTATE is an independent original project. It is not affiliated with Rockstar Games or Grand Theft Auto and does not use their proprietary code, maps, characters, dialogue, music, or assets. It is also independent of ULTRON-JARVIS; no ULTRON runtime or services are required.

## Documentation

See `docs/` for architecture, security, world generation, economy, operations, privacy, legal templates and platform roadmap.

Legal documents are drafts and are not legal advice. Obtain qualified review before public launch or handling user data, payments, or digital assets.
