"""Bounded HTTPS transfers of single public resources. No source parsing."""

import hashlib
import http.client as http
import random
import re
import socket
import ssl
import time
import uuid
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from threading import Timer
from typing import Iterator
from urllib.parse import urljoin, urlsplit

from . import archive
from .config import positive_int
from .manifest import acquired_manifest

HOSTS = {"opendata.infrabel.be", "fr.ftp.opendatasoft.com"}
TRANSIENT = {408, 429, 500, 502, 503, 504}


class TransferError(Exception):
    """A permanent failure or exhausted transfer budget."""


class Retryable(Exception):
    """A temporary failure may restart from byte zero."""

    def __init__(self, message: str, retry_after: float = 0):
        super().__init__(message)
        self.retry_after = retry_after


@dataclass
class Budget:
    limit: int
    deadline: float
    used: int = 0

    def remaining_time(self) -> float:
        seconds = self.deadline - time.monotonic()
        if seconds <= 0:
            raise TransferError("Transfer deadline exceeded")
        return seconds


def retry_seconds(value: str | None) -> float:
    """Accept both Retry-After formats. Fall back to backoff on malformed dates."""
    if not value:
        return 0
    if re.fullmatch(r"[0-9]+", value):
        return float(value)
    try:
        return max(0, parsedate_to_datetime(value).timestamp() - time.time())
    except (ValueError, TypeError, OverflowError, OSError):
        return 0


def interrupt(sock: socket.socket) -> None:
    """Stop a slow response even when individual reads keep making progress."""
    with suppress(OSError):
        sock.shutdown(socket.SHUT_RDWR)


@contextmanager
def response(url: str, prefix: int | None, budget: Budget,
             timeout: int) -> Iterator[tuple[http.HTTPResponse, str]]:
    """Follow at most three redirects, validating every hop before connecting."""
    headers = {"Accept-Encoding": "identity"}
    if prefix is not None:
        headers["Range"] = f"bytes=0-{prefix - 1}"
    for hop in range(4):
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc not in HOSTS or parts.fragment:
            raise TransferError("Destination outside approved public HTTPS hosts")
        # HTTPSConnection uses the standard verified TLS context.
        conn = http.HTTPSConnection(parts.netloc, timeout=min(timeout, budget.remaining_time()))
        timer = None
        try:
            conn.connect()
            timer = Timer(budget.remaining_time(), interrupt, args=(conn.sock,))
            timer.start()
            target = parts.path or "/"
            if parts.query:
                target += "?" + parts.query
            conn.request("GET", target, headers=headers)
            with conn.getresponse() as reply:
                budget.remaining_time()
                if reply.status in {301, 302, 303, 307, 308}:
                    location = reply.getheader("Location")
                    if not location or hop == 3:
                        raise TransferError("Missing or excessive redirects")
                    url = urljoin(url, location)
                    continue
                if reply.status in TRANSIENT:
                    raise Retryable(f"HTTP {reply.status}", retry_seconds(reply.getheader("Retry-After")))
                # Discard query strings from recorded URLs. Filters belong in the plan.
                yield reply, parts._replace(query="").geturl()
                return
        finally:
            if timer is not None:
                timer.cancel()
            conn.close()
    raise TransferError("Redirect limit exceeded")


def check_headers(reply: http.HTTPResponse, prefix: int | None, remaining: int) -> int | None:
    """Validate framing and the exact requested prefix before any body read."""
    expected_status = 206 if prefix is not None else 200
    if reply.status != expected_status:
        raise TransferError(f"Expected HTTP {expected_status}, received {reply.status}")
    if reply.getheader("Content-Encoding", "identity").lower() != "identity":
        raise TransferError("Unexpected content encoding")
    if reply.getheader("Content-Type", "").lower().startswith("text/html"):
        raise TransferError("Unexpected HTML response")
    size = reply.getheader("Content-Length")
    encoding = reply.getheader("Transfer-Encoding")
    if encoding is not None and (encoding.lower() != "chunked" or size is not None):
        raise TransferError("Ambiguous or unsupported HTTP framing")
    if size is not None and not re.fullmatch(r"[0-9]{1,20}", size):
        raise TransferError("Invalid Content-Length")
    length = int(size) if size is not None else None
    if length is not None and length > remaining:
        raise TransferError("Content-Length exceeds remaining byte budget")
    span = reply.getheader("Content-Range")
    if prefix is not None:
        match = re.fullmatch(r"bytes 0-([0-9]{1,20})/([0-9]{1,20})", span or "")
        if not match or int(match[1]) != prefix - 1 or int(match[2]) <= prefix:
            raise TransferError("Content-Range must describe the requested strict prefix")
        if length is not None and length != prefix:
            raise TransferError("Content-Length disagrees with requested prefix")
    elif span is not None:
        raise TransferError("Unexpected Content-Range on full transfer")
    return length


def stream(reply: http.HTTPResponse, part: Path, budget: Budget, chunk: int,
           prefix: int | None) -> tuple[int, str]:
    """Count all body bytes, including bytes from attempts that later fail."""
    length = check_headers(reply, prefix, budget.limit - budget.used)
    digest = hashlib.sha256()
    size = 0
    with part.open("wb") as file:
        while length is None or size < length:
            budget.remaining_time()
            left = budget.limit - budget.used
            if left <= 0:
                raise TransferError("Byte budget exhausted before confirmed end of body")
            # read1 returns buffered data before requesting more from the socket.
            block = reply.read1(min(chunk, left))
            if not block:
                break
            budget.used += len(block)
            size += len(block)
            if prefix is not None and size > prefix:
                raise TransferError("Response exceeds requested prefix")
            if length is not None and size > length:
                raise TransferError("Response exceeds declared length")
            file.write(block)
            digest.update(block)
    if size == 0 or (length is not None and size != length) or (prefix and size != prefix):
        raise Retryable("Empty or truncated response")
    return size, digest.hexdigest()


def acquire(plan: dict, url: str, root: Path, *, max_bytes: int,
            prefix_bytes: int | None = None) -> dict:
    """Archive one resolved resource. The caller must supply a finite byte cap."""
    positive_int(max_bytes, "max_bytes")
    settings = plan["download"]
    cap = settings["max_mib"]
    for key in ("chunk_bytes", "attempts", "timeout_seconds", "deadline_seconds"):
        positive_int(settings[key], key)
    if cap is not None and max_bytes > cap * 1024**2:
        raise TransferError("Requested budget exceeds the configured source limit")
    if prefix_bytes is not None:
        positive_int(prefix_bytes, "prefix_bytes")
        if prefix_bytes > max_bytes:
            raise TransferError("Range exceeds byte budget")
    scope = "partial" if prefix_bytes is not None else "full"
    plan = {**plan, "scope": scope, "download": {
        **settings, "max_bytes": max_bytes, "prefix_bytes": prefix_bytes,
    }}
    root = root.resolve()
    folder = archive.directory(root, "archive", plan["source_id"],
                               plan["requested_period"]["value"], scope)
    start = time.monotonic()
    run_id = uuid.uuid4().hex
    started_at = datetime.now(UTC).isoformat()
    budget = Budget(max_bytes, start + settings["deadline_seconds"])
    for attempt in range(1, settings["attempts"] + 1):
        if prefix_bytes is not None and prefix_bytes > max_bytes - budget.used:
            raise TransferError("Remaining byte budget cannot cover the requested prefix")
        with archive.temporary(folder) as part:
            try:
                with response(url, prefix_bytes, budget, settings["timeout_seconds"]) as (reply, final):
                    size, digest = stream(reply, part, budget, settings["chunk_bytes"], prefix_bytes)
            except ssl.SSLCertVerificationError as error:
                raise TransferError("TLS certificate verification failed") from error
            except (Retryable, TimeoutError, ConnectionError, http.IncompleteRead,
                    socket.gaierror, ssl.SSLEOFError) as error:
                if isinstance(error, socket.gaierror) and error.errno != socket.EAI_AGAIN:
                    raise TransferError("Host lookup failed") from error
                if attempt == settings["attempts"] or budget.used >= max_bytes:
                    raise TransferError("Transfer failed within attempt or byte limit") from error
                wait = max(getattr(error, "retry_after", 0), 2 ** attempt + random.random())
                if wait >= budget.remaining_time():
                    raise TransferError("Retry would exceed transfer deadline") from error
                time.sleep(wait)
                continue
            budget.remaining_time()
            path = archive.publish(part, digest, plan["expected_format"])
        document = acquired_manifest(plan, {
            "run_id": run_id,
            "started_at_utc": started_at,
            "finished_at_utc": datetime.now(UTC).isoformat(),
            "duration_seconds": time.monotonic() - start,
            "final_url": final,
            "http_status": reply.status,
            "content_length": reply.getheader("Content-Length"),
            "content_range": reply.getheader("Content-Range"),
            "scope": scope,
            "size_bytes": size,
            "transferred_bytes": budget.used,
            "sha256": digest,
            "archive_path": path.relative_to(root).as_posix(),
            "attempts": attempt,
        })
        archive.save_manifest(root, document)
        return document
    raise TransferError("No transfer attempts configured")
