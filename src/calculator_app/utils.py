"""
Utility functions for the calculator app.
"""


def format_number(value: float) -> str:
    """Formats a number to be more readable, removing .0 if it's an integer."""
    if value == int(value):
        return str(int(value))
    return str(value)
