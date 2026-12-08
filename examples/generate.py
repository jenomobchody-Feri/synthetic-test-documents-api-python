"""Generate a synthetic test document: validate -> generate (CHARGED) -> poll -> save preview -> finalize.

Usage:
  python examples/generate.py <slug>                          dry run: shows what would be sent and the cost
  python examples/generate.py <slug> --yes                    generate with sample values
  python examples/generate.py <slug> --yes --fields f.json    your values (see examples/template.py)
  python examples/generate.py <slug> --yes --design 820 --finalize
  python examples/generate.py <slug> --yes --fields fixed.json --replaces <job_id>   correct a preview
  python examples/generate.py --finalize-job <job_id>         finalize an earlier job (free)

Image fields in --fields can name a file ("@signature.png"); it is converted to a data URI.
"""
import argparse
import json
import sys
from pathlib import Path

from _common import OUT, client, run, show
from veristack import demo_fields, image_data_uri, validate_fields


def load_fields(path: str) -> dict:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return {k: image_data_uri(v[1:]) if isinstance(v, str) and v.startswith("@") else v for k, v in raw.items()}


def finalize(vs, job_id: str) -> None:
    res = vs.finalize(job_id)
    path = OUT / f"{job_id}-final.jpg"
    path.write_bytes(vs.download(res["download_url"]))
    print(f"Finalized{' (already was)' if res.get('already') else ''} -> {path}")
    print("Download links are temporary; keep your own copy.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--fields")
    ap.add_argument("--design", type=int)
    ap.add_argument("--replaces")
    ap.add_argument("--yes", action="store_true", help="actually generate (charged)")
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--finalize-job")
    args = ap.parse_args()

    vs = client()
    OUT.mkdir(exist_ok=True)

    if args.finalize_job:
        return finalize(vs, args.finalize_job)
    if not args.slug:
        ap.print_usage()
        sys.exit(1)

    template = vs.get_template(args.slug)
    if not template["available"]:
        sys.exit(f"{args.slug} is not available yet (coming soon).")
    fields = load_fields(args.fields) if args.fields else demo_fields(template)

    # Validate locally first: a rejected request is refunded, but a wrong-but-valid one is not.
    problems = validate_fields(template, fields)
    if problems:
        sys.exit("Fix these fields first:\n  " + "\n  ".join(problems))

    bal = vs.balance()
    unmetered = " (unmetered)" if bal.get("unmetered") else ""
    print(f"{template['title']} | ${bal['price_per_document_usd']} per preview | balance ${bal['balance_usd']}{unmetered}")

    if not args.yes:
        show("Dry run: fields that would be sent", fields)
        print("\nNothing was charged. Add --yes to generate.")
        return

    job = vs.generate(args.slug, fields, design_id=args.design, replaces_job_id=args.replaces)
    dup = " (duplicate of a recent identical request)" if job.get("duplicate") else ""
    print(f"\nJob {job['job_id']}{dup} | charged ${job['charged_usd']} | finalize before {job['hold_expires']}")

    last = {"status": None}

    def tick(j):
        if j["status"] != last["status"]:
            last["status"] = j["status"]
            print(f"  {j['status']}")

    done = vs.wait_for_job(job["job_id"], on_tick=tick)
    if done["status"] == "error":
        sys.exit(f"Generation failed: {done.get('error')}")

    preview = OUT / f"{job['job_id']}-preview.jpg"
    preview.write_bytes(vs.download(done["preview_url"]))
    print(f"Watermarked preview -> {preview}")

    if args.finalize:
        finalize(vs, job["job_id"])
    else:
        print(f"\nCheck the preview, then finalize (free):\n  python examples/generate.py --finalize-job {job['job_id']}")


if __name__ == "__main__":
    run(main)
