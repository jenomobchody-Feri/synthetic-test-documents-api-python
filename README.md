# Synthetic test document API examples for Python: generate test ID documents for KYC QA

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
[![API docs](https://img.shields.io/badge/docs-veristack.id-155737)](https://veristack.id/docs?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=badge#synthetic)

Runnable Python examples and a browser demo for the [Veristack synthetic document generation API](https://veristack.id/apis/synthetic-document-generation?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=intro). Generate clearly fictional, watermarked test documents (passports, ID cards, driver's licenses and more) from templates, so you can build and QA identity verification flows without real personal data. Python 3.9+, only `requests`.

**[Get an API key](https://veristack.id/get-api-key?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=quicklinks)** |
**[API reference](https://veristack.id/docs?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=quicklinks#synthetic)** |
**[Try it in the browser](https://veristack.id/playground?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=quicklinks)** |
**[Step-by-step guide](https://veristack.id/guides/generate-synthetic-test-ids?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=quicklinks)**

> **Test data only.** Every generated document is clearly fictional and watermarked until finalized. It is meant for building and testing identity verification flows. Never present it as a real identity document.

| Endpoint | What it does | Cost | Client method |
|---|---|---|---|
| `GET /synthetic/templates` | Lists templates (`country`, `type`, `q`, `page`, `per_page`) | free | `list_templates()`, `all_templates()` |
| `GET /synthetic/templates/facets` | Countries and types, with counts | free | `template_facets()` |
| `GET /synthetic/templates/{slug}` | The template's form: sections, fields, designs | free | `get_template(slug)` |
| `POST /synthetic/generate` | Starts a watermarked preview | **charged** | `generate(template, fields, design_id=None, replaces_job_id=None)` |
| `GET /synthetic/generate/{job_id}` | Job status: `pending` -> `running` -> `done` / `error` | free | `get_job(id)`, `wait_for_job(id)` |
| `POST /synthetic/generate/{job_id}/finalize` | The unwatermarked file | free | `finalize(id)` |
| `GET /synthetic/balance` | Balance and price per document | free | `balance()` |
| `GET` / `DELETE /synthetic/saved[/{id}[/image]]` | Your saved documents | free | `list_saved()`, `get_saved()`, `saved_image()`, `delete_saved()` |

## Setup

```bash
python -m venv .venv && .venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                              # macOS/Linux: cp; then set VERISTACK_API_KEY
```

## Command-line flow

```bash
python examples/browse.py                                  # types, countries, first templates
python examples/browse.py --country Germany --type passport

python examples/template.py ssn                            # the form, plus out/ssn.fields.json to edit

python examples/generate.py ssn                            # dry run: validates, shows what would be sent (free)
python examples/generate.py ssn --yes --fields out/ssn.fields.json         # charged -> out/<job>-preview.jpg
python examples/generate.py --finalize-job <job_id>                         # free -> out/<job>-final.jpg
python examples/generate.py ssn --yes --fields fixed.json --replaces <job_id>   # correct a preview (charged)

python examples/saved.py                                   # balance + saved documents
python examples/saved.py --get 12 | --image 12 | --delete 12
```

In a fields file, an image field can name a file, for example `"signature_data": "@sig.png"`.
The script turns it into the required `data:image/png;base64,...` URI.

`generate.py` only spends money with `--yes`. Before that, it checks your values against the
template (required fields, select options, image format), so you don't pay for a mistake.

## Browser demo

```bash
python web/server.py      # http://localhost:3043
```

The page has a template catalog with filters and paging, and a studio where you pick a design
and fill a form that follows the template's sections. It checks your values, asks you to confirm
the charge, polls the job, then shows the preview and lets you finalize. There is also a saved
documents tab. `web/server.py` forwards only the synthetic endpoints and adds `X-API-Key` on the
server. The page (`web/public/`) is HTML and JavaScript. It uses `web/lib/fields.js`, the
JavaScript twin of `veristack/fields.py`.

## Using the client

```python
from veristack import Veristack, demo_fields, validate_fields, image_data_uri

vs = Veristack(api_key="...")
t = vs.get_template("ssn")
fields = {**demo_fields(t), "name": "Test Person", "signature_data": image_data_uri("sig.png")}
assert not validate_fields(t, fields)

job = vs.generate(t["slug"], fields)                 # charged
done = vs.wait_for_job(job["job_id"])
if done["status"] == "done":
    url = vs.finalize(job["job_id"])["download_url"] # free
    open("doc.jpg", "wb").write(vs.download(url))
```

## Rules from the docs

- **Every preview is charged**, including corrections (`replaces_job_id`). If the request is rejected, you are refunded. Finalizing is free.
- Sending the same template, design and fields within 10 minutes returns the existing job with `"duplicate": true`, and that request is **still charged**. After a timeout, poll the job you have before you retry.
- Poll every 3-5 seconds. Most previews finish in under a minute.
- Finalize before `hold_expires`. Finalizing is safe to retry: a repeat call returns `"already": true`.
- `preview_url` and `download_url` are temporary, so download the finished file and store it yourself.
- Errors: `402 insufficient_funds`, `404 template_not_found` / `job_not_found`, `422 missing_fields` / `invalid_fields`, `409 job_not_ready` / `hold_released`, `429 rate_limited` / `concurrency_limit`, `503 generation_unavailable` / `finalize_disabled`.

## Learn more

- [Product page](https://veristack.id/apis/synthetic-document-generation?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=learn-more)
- [Guide: Generate synthetic test IDs](https://veristack.id/guides/generate-synthetic-test-ids?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=learn-more)
- [KYC testing with synthetic documents](https://veristack.id/use-cases/kyc-testing-synthetic-documents?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=learn-more)
- [Pricing](https://veristack.id/pricing?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=learn-more)
- [API reference](https://veristack.id/docs?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=learn-more#synthetic)

## Other Veristack examples

- [Face recognition (JavaScript)](https://github.com/veristack-ai/face-recognition-api-javascript)
- [Face recognition (Python)](https://github.com/veristack-ai/face-recognition-api-python)
- [ID document verification (JavaScript)](https://github.com/veristack-ai/id-document-verification-api-javascript)
- [ID document verification (Python)](https://github.com/veristack-ai/id-document-verification-api-python)
- [Synthetic test documents (JavaScript)](https://github.com/veristack-ai/synthetic-test-documents-api-javascript)

## About Veristack

[Veristack](https://veristack.id/?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=about) provides developer APIs for face recognition, face liveness,
ID document verification and synthetic test documents, all behind one API key.
Questions or integration help: [veristack.id](https://veristack.id/?utm_source=github&utm_medium=readme&utm_campaign=synthetic-test-documents-api-python&utm_content=contact).
