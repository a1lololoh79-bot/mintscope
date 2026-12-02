"""Source ledger: every number in a report points back to one fetch.

The design rule for this project is that no figure appears in the evidence
bundle without a ledger entry naming the exact URL, the HTTP status, the time
it was read, and a hash of the body. Reviewers can re-run the fetch and compare.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field, asdict
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass
class Source:
    id: str
    kind: str            # "coingecko" | "solana-rpc"
    url: str
    fetched_at: str
    status: int
    body_sha256: str
    note: str = ""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Ledger:
    sources: list[Source] = field(default_factory=list)
    _by_key: dict[str, Source] = field(default_factory=dict)

    def add(self, kind: str, url: str, body: str, status: int, note: str = "") -> Source:
        src = Source(
            id=f"s{len(self.sources) + 1}",
            kind=kind,
            url=url,
            fetched_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            status=status,
            body_sha256=hashlib.sha256(body.encode()).hexdigest()[:16],
            note=note,
        )
        self.sources.append(src)
        return src

    def by_id(self, sid: str) -> Source | None:
        for s in self.sources:
            if s.id == sid:
                return s
        return None

    def as_list(self) -> list[dict[str, Any]]:
        return [s.as_dict() for s in self.sources]


class FetchError(RuntimeError):
    """A source could not be read. Callers must degrade, never invent."""

    def __init__(self, url: str, detail: str):
        super().__init__(f"{url}: {detail}")
        self.url = url
        self.detail = detail


def fetch_json(url: str, headers: dict[str, str] | None = None,
               timeout: int = 25, attempts: int = 4,
               ledger: Ledger | None = None,
               kind: str = "http", note: str = "") -> tuple[Any, Source | None]:
    """GET a JSON document with backoff, recording it in the ledger.

    Retries 429 and 5xx up to ``attempts`` times, honouring Retry-After when
    present. Raises FetchError with the real reason so the report can print it
    instead of a made-up value.
    """
    last = "no attempt"
    for attempt in range(attempts):
        req = Request(url, headers={"User-Agent": "MintScope/1.0", "Accept": "application/json",
                                    **(headers or {})})
        try:
            with urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode("utf-8", "replace")
                src = ledger.add(kind, url, body, resp.status, note) if ledger else None
                import json
                return json.loads(body), src
        except HTTPError as exc:
            body = exc.read().decode("utf-8", "replace") if exc.fp else ""
            last = f"HTTP {exc.code}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                wait = exc.headers.get("Retry-After") if exc.headers else None
                try:
                    delay = float(wait) if wait else 1.5 * (2 ** attempt)
                except ValueError:
                    delay = 1.5 * (2 ** attempt)
                time.sleep(min(delay, 20))
                continue
            raise FetchError(url, f"{last}: {body[:200]}")
        except URLError as exc:
            last = f"network error: {exc.reason}"
            if attempt < attempts - 1:
                time.sleep(1.5 * (2 ** attempt))
                continue
            raise FetchError(url, last)
    raise FetchError(url, last)
