"""Helpers for template forms. (The browser page uses the JavaScript twin, web/lib/fields.js.)"""
from __future__ import annotations

import base64
import re
from pathlib import Path

# 1x1 white PNG. The demo uses it for required image fields (signature, photo) when you give none.
PLACEHOLDER_PNG = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII="
)
_DATA_URI = re.compile(r"^data:image/(png|jpe?g);base64,")


def suggested_value(f: dict) -> str:
    """A field's suggested value: example -> default -> placeholder -> first option."""
    for key in ("example", "default", "placeholder"):
        if f.get(key) not in (None, ""):
            return str(f[key])
    opts = f.get("options") or []
    return str(opts[0]["value"]) if opts else ""


def demo_fields(template: dict, all_fields: bool = False) -> dict[str, str]:
    """Sample values, enough to generate a test document: text/select fields get their
    suggested value, required image fields get a placeholder PNG."""
    out: dict[str, str] = {}
    for f in template.get("fields") or []:
        if f.get("input") == "image":
            if f.get("required"):
                out[f["name"]] = PLACEHOLDER_PNG
            continue
        v = suggested_value(f)
        if v:
            out[f["name"]] = v
        elif f.get("required"):
            out[f["name"]] = "TEST"
        elif all_fields:
            out[f["name"]] = ""
    return out


def validate_fields(template: dict, values: dict) -> list[str]:
    """Check values before generating, because every generate call is charged.
    Returns a list of problems ([] = ok)."""
    problems = []
    by_name = {f["name"]: f for f in template.get("fields") or []}
    for name, f in by_name.items():
        v = values.get(name)
        empty = v is None or str(v).strip() == ""
        if f.get("required") and empty:
            problems.append(f"{name}: required ({f.get('label', name)})")
        if empty:
            continue
        opts = f.get("options") or []
        if f.get("input") == "select" and opts and str(v) not in {str(o["value"]) for o in opts}:
            problems.append(f"{name}: must be one of {', '.join(str(o['value']) for o in opts)}")
        if f.get("input") == "image" and not _DATA_URI.match(str(v)):
            problems.append(f"{name}: must be a data URI (data:image/png;base64,...)")
    problems += [f"{k}: not a field of this template" for k in values if k not in by_name]
    return problems


def fields_by_section(template: dict) -> list[dict]:
    """Group fields by section, in the template's section order."""
    sections = [{**s, "fields": []} for s in template.get("sections") or []]
    other = {"id": "_other", "title": "Other", "fields": []}
    for f in template.get("fields") or []:
        target = next((s for s in sections if s["id"] == f.get("section")), other)
        target["fields"].append(f)
    return [s for s in [*sections, other] if s["fields"]]


def image_data_uri(path: str | Path) -> str:
    """Read a PNG/JPEG file as a data URI, for image fields."""
    p = Path(path)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
