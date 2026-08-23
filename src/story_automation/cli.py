from __future__ import annotations

import argparse
import sys

from story_automation.bootstrap import create_story_service_for_backend
from story_automation.config import Settings
from story_automation.exceptions import StoryAutomationError
from story_automation.logging_config import configure_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="story_automation")
    subparsers = parser.add_subparsers(dest="command", required=True)
    create_parser = subparsers.add_parser("create", help="Generate and save a story")
    create_parser.add_argument("--idea", required=True, help="Vietnamese story idea")
    create_parser.add_argument(
        "--storage",
        required=True,
        choices=["excel", "google_sheets"],
        help="Storage backend: excel or google_sheets",
    )
    args = parser.parse_args(argv)

    settings = Settings()
    configure_logging(settings.log_level)

    if args.command == "create":
        return _create(args.idea, args.storage, settings)
    return 2


def _create(idea: str, storage_backend: str, settings: Settings) -> int:
    try:
        result = create_story_service_for_backend(
            storage_backend,
            settings,
        ).create_story(idea, storage_backend=storage_backend)
    except StoryAutomationError as exc:
        print(f"status: {exc.status}", file=sys.stderr)
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"status: {result.status}")
    print(f"story_id: {result.story_id}")
    print(f"storage_backend: {result.storage_backend}")
    print(f"saved_location: {result.saved_location}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
