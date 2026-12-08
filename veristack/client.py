"""Veristack synthetic document APIs: fictional test documents for QA, watermarked until finalized.

    GET    /synthetic/templates                     list templates (country, type, q, page, per_page)
    GET    /synthetic/templates/facets              countries and types, with counts
    GET    /synthetic/templates/{slug}              a template's form: sections, fields, designs
    POST   /synthetic/generate                      start a watermarked preview (CHARGED)
    GET    /synthetic/generate/{job_id}             job status: pending -> running -> done | error
    POST   /synthetic/generate/{job_id}/finalize    unwatermarked file (free, safe to retry)
    GET    /synthetic/balance                       balance, price per document
    GET    /synthetic/saved[/{id}[/image]]          your saved documents
    DELETE /synthetic/saved/{id}
"""
from __future__ import annotations

import time
from typing import Any, Callable
from urllib.parse import quote

from .core import VeristackCore


class Veristack(VeristackCore):
    def list_templates(self, country=None, type=None, q=None, page=None, per_page=None) -> dict[str, Any]:
        """Returns ``{data: [template], current_page, last_page, per_page, total}``."""
        return self.request("GET", "/synthetic/templates",
                            params={"country": country, "type": type, "q": q, "page": page, "per_page": per_page})

    def all_templates(self, **filters) -> list[dict]:
        """Every page of list_templates, as one list."""
        out, page = [], 1
        while True:
            res = self.list_templates(**filters, page=page, per_page=200)
            out += res["data"]
            if page >= res["last_page"]:
                return out
            page += 1

    def template_facets(self) -> dict[str, Any]:
        """Returns ``{countries: [{value, count}], types: [{value, label, count}]}``."""
        return self.request("GET", "/synthetic/templates/facets")

    def get_template(self, slug: str) -> dict[str, Any]:
        """Returns ``{id, title, slug, type, country, available, price_usd, sections, fields, designs}``."""
        return self.request("GET", f"/synthetic/templates/{quote(slug)}")

    def generate(self, template: str | int, fields: dict, design_id: int | None = None,
                 replaces_job_id: str | None = None) -> dict[str, Any]:
        """Start a watermarked preview. CHARGED every call, including corrections and duplicates.

        Returns ``{job_id, status, hold_expires, charged_usd, duplicate?}``.
        """
        body = {"template": template, "fields": fields}
        if design_id is not None:
            body["design_id"] = design_id
        if replaces_job_id:
            body["replaces_job_id"] = replaces_job_id
        return self.request("POST", "/synthetic/generate", json=body)

    def get_job(self, job_id: str) -> dict[str, Any]:
        """Returns ``{job_id, status, preview_url?, download_url?, watermarked, finalized, error?}``."""
        return self.request("GET", f"/synthetic/generate/{quote(job_id)}")

    def wait_for_job(self, job_id: str, interval: float = 4.0, timeout: float = 180.0,
                     on_tick: Callable[[dict], None] | None = None) -> dict[str, Any]:
        """Poll every 3-5 s (as the docs advise) until the job is done or errored."""
        deadline = time.time() + timeout
        while True:
            job = self.get_job(job_id)
            if on_tick:
                on_tick(job)
            if job["status"] in ("done", "error"):
                return job
            if time.time() > deadline:
                raise TimeoutError(f"Job {job_id} still {job['status']!r} after {timeout:.0f}s")
            time.sleep(interval)

    def finalize(self, job_id: str) -> dict[str, Any]:
        """Returns ``{job_id, download_url, already?}``. Status must be "done"; finalize before hold_expires."""
        return self.request("POST", f"/synthetic/generate/{quote(job_id)}/finalize")

    def balance(self) -> dict[str, Any]:
        """Returns ``{balance_usd, price_per_document_usd, documents_affordable, unmetered}``."""
        return self.request("GET", "/synthetic/balance")

    def list_saved(self) -> dict[str, Any]:
        """Returns ``{data: [{id, job_id, template, template_title, clean, created_at, expires_at, thumb}], limit}``."""
        return self.request("GET", "/synthetic/saved")

    def get_saved(self, saved_id: int) -> dict[str, Any]:
        """Returns ``{id, job_id, template, design_id, clean, fields}``."""
        return self.request("GET", f"/synthetic/saved/{int(saved_id)}")

    def saved_image(self, saved_id: int) -> bytes:
        """The saved image (the clean file once finalized)."""
        return self.download(f"{self.base_url}/synthetic/saved/{int(saved_id)}/image")

    def delete_saved(self, saved_id: int) -> dict[str, Any]:
        return self.request("DELETE", f"/synthetic/saved/{int(saved_id)}")
