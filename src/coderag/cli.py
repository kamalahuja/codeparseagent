"""CLI for coderag package"""

import sys
from typing import Optional


def greet(name: Optional[str] = None) -> str:
    """Return a greeting for the given name or 'world'.

    Args:
        name: Optional name string.

    Returns:
        A greeting string.
    """
    if not name:
        name = "world"
    return f"Hello, {name}!"


def main(argv=None):
    """Console entry point.

    Reads optional first arg as name.
    """
    if argv is None:
        argv = sys.argv[1:]
    name = argv[0] if argv else None
    print(greet(name))


if __name__ == "__main__":
    main()
