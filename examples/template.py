"""Show one template's form and write a starter fields file you can edit (free).

Usage: python examples/template.py <slug>
Writes out/<slug>.fields.json, ready for: python examples/generate.py <slug> --fields out/<slug>.fields.json
"""
import json
import sys

from _common import OUT, client, run
from veristack import demo_fields, fields_by_section


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python examples/template.py <slug>   (find slugs with examples/browse.py)")
    vs = client()
    t = vs.get_template(sys.argv[1])

    print(f"{t['title']}  ({t['type_label']}, {t['country']})")
    print(f"Available: {'yes' if t['available'] else 'no (coming soon)'} | ${t['price_usd']} per preview")

    for s in fields_by_section(t):
        print(f"\n[{s['title']}]")
        for f in s["fields"]:
            extra = []
            if f.get("input") == "select":
                extra.append("options: " + " | ".join(str(o["value"]) for o in f.get("options") or []))
            if f.get("input") == "image":
                extra.append("base64 data URI, or @file.png in a fields file")
            if f.get("format"):
                extra.append(f"format {f['format']}")
            if f.get("example") or f.get("placeholder"):
                extra.append(f"e.g. {f.get('example') or f.get('placeholder')}")
            req = "*" if f.get("required") else " "
            print(f"  {req} {f['name']:<26} {f['label']}" + (f"  ({' | '.join(extra)})" if extra else ""))

    if t.get("designs"):
        print("\nDesigns (use --design <id>):")
        for d in t["designs"]:
            print(f"  {d['id']:<6} {d['name']}{'  (default)' if d.get('is_default') else ''}")

    OUT.mkdir(exist_ok=True)
    path = OUT / f"{t['slug']}.fields.json"
    path.write_text(json.dumps(demo_fields(t, all_fields=True), indent=2))
    print(f"\n* = required. Starter values written to {path}. Edit it, then:")
    print(f"  python examples/generate.py {t['slug']} --fields {path}")


if __name__ == "__main__":
    run(main)
