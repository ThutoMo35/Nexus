"""Command-line interface."""
from __future__ import annotations

import argparse
import json

from nexus.core import default_registry, system_health
from nexus.recommendations import RecommendationEngine


def main() -> None:
    parser = argparse.ArgumentParser(prog="nexus", description="ULTRON NEXUS foundation tools")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Run local core health checks")
    rec = sub.add_parser("recommend", help="Create a structured recommendation")
    rec.add_argument("--problem", required=True)
    rec.add_argument("--action", default="Investigate the baseline, test a bounded change, and measure the result")
    rec.add_argument("--domain", default="general")
    rec.add_argument("--title", default="NEXUS recommendation")
    args = parser.parse_args()

    if args.command == "doctor":
        health = system_health()
        health["capabilities"] = [
            {"name": item.name, "status": item.status} for item in default_registry().list()
        ]
        print(json.dumps(health, indent=2))
    elif args.command == "recommend":
        result = RecommendationEngine().create(
            title=args.title, problem=args.problem, action=args.action, domain=args.domain
        )
        print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    main()
