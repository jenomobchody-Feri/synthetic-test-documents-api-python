"""Your saved synthetic documents and balance (free).

Usage:
  python examples/saved.py                 list + balance
  python examples/saved.py --get 12        field values it was generated from
  python examples/saved.py --image 12      save the image to out/saved-12.jpg
  python examples/saved.py --delete 12
"""
import argparse

from _common import OUT, client, run, show


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--get", type=int)
    g.add_argument("--image", type=int)
    g.add_argument("--delete", type=int)
    args = ap.parse_args()
    vs = client()

    if args.get:
        return show(f"GET /synthetic/saved/{args.get}", vs.get_saved(args.get))
    if args.image:
        OUT.mkdir(exist_ok=True)
        path = OUT / f"saved-{args.image}.jpg"
        path.write_bytes(vs.saved_image(args.image))
        return print(f"Saved to {path}")
    if args.delete:
        return show(f"DELETE /synthetic/saved/{args.delete}", vs.delete_saved(args.delete))

    bal = vs.balance()
    unmetered = " | unmetered key" if bal.get("unmetered") else ""
    print(f"Balance ${bal['balance_usd']} | ${bal['price_per_document_usd']}/document | covers {bal['documents_affordable']}{unmetered}")

    saved = vs.list_saved()
    print(f"\nSaved documents ({len(saved['data'])}/{saved['limit']}):")
    if not saved["data"]:
        print("  none yet. Run examples/generate.py")
    for d in saved["data"]:
        title = d.get("template_title") or d["template"]
        state = "final  " if d["clean"] else "preview"
        created = str(d["created_at"])[:16].replace("T", " ")
        expires = str(d.get("expires_at") or "-")[:10]
        print(f"  #{d['id']:<5} {title:<32} {state}  {created}  expires {expires}")


if __name__ == "__main__":
    run(main)
