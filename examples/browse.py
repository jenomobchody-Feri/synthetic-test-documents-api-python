"""Browse the template catalog (free).

Usage: python examples/browse.py [--country Germany] [--type passport] [--q license] [--all]
"""
import argparse

from _common import client, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country")
    ap.add_argument("--type")
    ap.add_argument("--q")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    vs = client()
    filters = {"country": args.country, "type": args.type, "q": args.q}

    if not any(filters.values()):
        facets = vs.template_facets()
        print("Document types:")
        for t in facets["types"]:
            print(f"  {t['count']:>4}  {t['value']:<22} {t['label']}")
        names = ", ".join(c["value"] for c in facets["countries"][:8])
        print(f"\nCountries: {len(facets['countries'])} ({names}, ...)")

    templates = vs.all_templates(**filters) if args.all else vs.list_templates(**filters, per_page=25)["data"]
    print(f"\nTemplates{'' if args.all else ' (first 25, use --all for every page)'}:")
    for t in templates:
        mark = "+" if t["available"] else "-"
        print(f"  {mark} {t['slug']:<40} {str(t['type_label']):<20} {t['country']}")
    print("\n+ available   | coming soon")
    print("Next: python examples/template.py <slug>")


if __name__ == "__main__":
    run(main)
