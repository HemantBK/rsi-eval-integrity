"""RSI Range identifier grammar."""
import re

SAFE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$")
