"""
Velodex — Entry Point
Full implementation: docs/agents/chunk-07-scheduler.md
"""
import argparse
import uvicorn
from velodex.config import settings


def main():
    parser = argparse.ArgumentParser(description="Velodex — UCI Cycling Weekly Digest")
    parser.add_argument("--run", action="store_true", help="Run digest now and exit")
    parser.add_argument("--use-cache", action="store_true", help="Use cached data")
    parser.add_argument("--week", type=str, help="ISO week e.g. 2026-08")
    parser.add_argument("--ai-summary", action="store_true", help="Include AI narrative")
    parser.add_argument("--reset-season", action="store_true", help="Reset season stats")
    parser.add_argument("--setup", action="store_true", help="Open setup wizard")
    args = parser.parse_args()

    if args.reset_season:
        confirm = input("Reset all season stats? This cannot be undone. [y/N]: ")
        if confirm.lower() in ("y", "yes"):
            from velodex.aggregator import reset_season_stats
            reset_season_stats()
            print("Season stats reset.")
        return

    if args.run:
        # TODO: implement in Chunk 07
        print("Run digest — implement in Chunk 07 (docs/agents/chunk-07-scheduler.md)")
        return

    # Default: start web server
    uvicorn.run(
        "velodex.web.app:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
