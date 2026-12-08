"""Veristack synthetic document API client."""
from .client import Veristack
from .core import VeristackError
from .fields import (
    PLACEHOLDER_PNG,
    demo_fields,
    fields_by_section,
    image_data_uri,
    suggested_value,
    validate_fields,
)

__all__ = [
    "Veristack", "VeristackError", "PLACEHOLDER_PNG", "demo_fields", "fields_by_section",
    "image_data_uri", "suggested_value", "validate_fields",
]
