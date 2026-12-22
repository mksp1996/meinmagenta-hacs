"""Pure functions for reading user-selected local router entity states."""
from math import isfinite

def numeric_value(value):
    """Unknown, unavailable, NaN and infinity are not real measurements."""
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (ValueError, TypeError, OverflowError):
        return None
    return result if isfinite(result) else None

def binary_value(value):
    """Do not confuse missing observations with an offline connection."""
    if value == "on":
        return True
    if value == "off":
        return False
    return None

def valid_entity_id(value, domain):
    """Validate a single configured entity reference, never a URL or template."""
    import re
    return isinstance(value, str) and re.fullmatch(rf"{domain}\.[a-z0-9_]+", value) is not None
