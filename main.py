"""Launch the P22 placement preparation chatbot."""

import sys

from src.placement_resource_finder import PlacementResourceFinder


def main():
    try:
        PlacementResourceFinder().run_interactive()
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Could not start the chatbot: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
