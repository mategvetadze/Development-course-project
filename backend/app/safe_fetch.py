"""Bounded public HTTP retrieval with DNS pinning and redirect/robots checks."""
from dataclasses import dataclass
from dataclasses import field
import http.client
import ipaddress
import socket
import ssl
import time
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

USER_AGENT = "CareerCardsPilot/1.0 (+https://github.com/mategvetadze/Development-course-project)"
MAX_BYTES = 2_000_000


class FetchError(Exception):
    def __init__(self, category: str, retry_after: int = 3600):
        self.category = category
        self.retry_after = min(86400, max(60, retry_after))
        super().__init__(category)


@dataclass
class Fetched:
    url: str
    text: str
    status: int
    etag: str | None = None
    modified: str | None = None
    headers: dict[str, str] = field(default_factory=dict)


def public_url(url: str, allowed_hosts: list[str] | None = None) -> str:
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").encode("idna").decode("ascii").lower()
        if parsed.scheme not in ("https", "http") or not host or parsed.username or parsed.password:
            raise ValueError()
        if parsed.port not in (None, 80, 443) or "\\" in url or any(ord(ch) < 33 for ch in url):
            raise ValueError()
        if allowed_hosts and host not in allowed_hosts:
            raise ValueError()
        try:
            literal = ipaddress.ip_address(host)
        except ValueError:
            literal = None
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal")) or (literal and not literal.is_global):
            raise ValueError()
        return urlunsplit((parsed.scheme, parsed.netloc.lower(), parsed.path or "/", parsed.query, ""))
    except (ValueError, UnicodeError):
        raise FetchError("unsafe_url") from None


def _addresses(host, port):
    try:
        addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError:
        raise FetchError("dns_failure") from None
    if not addresses or any(not ipaddress.ip_address(row[4][0]).is_global for row in addresses):
        raise FetchError("unsafe_address")
    return addresses


def _once(url, headers, timeout):
    parsed = urlsplit(url)
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    addresses = _addresses(parsed.hostname, port)
    connection = http.client.HTTPConnection(parsed.hostname, port, timeout=timeout)
    # Connect to an already validated address, with the original TLS SNI/Host.
    # This avoids a second DNS lookup (and DNS rebinding) inside the HTTP library.
    sock = socket.create_connection(addresses[0][4][:2], timeout=timeout)
    try:
        if parsed.scheme == "https":
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=parsed.hostname)
        connection.sock = sock
        path = urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
        connection.request("GET", path, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity", **headers})
        response = connection.getresponse()
        if response.getheader("Content-Encoding", "identity") not in ("identity", ""):
            raise FetchError("unsupported_encoding")
        if int(response.getheader("Content-Length", "0")) > MAX_BYTES:
            raise FetchError("response_too_large")
        content = bytearray()
        end = time.monotonic() + timeout
        while True:
            if time.monotonic() > end:
                raise FetchError("response_timeout")
            chunk = response.read(min(65536, MAX_BYTES + 1 - len(content)))
            if not chunk:
                break
            content.extend(chunk)
            if len(content) > MAX_BYTES:
                raise FetchError("response_too_large")
        return response.status, dict((key.lower(), value) for key, value in response.getheaders()), bytes(content)
    finally:
        connection.close()
        sock.close()


def fetch(url, allowed_hosts=None, *, etag=None, modified=None, timeout=15, allow_missing=False):
    headers = {}
    if etag:
        headers["If-None-Match"] = etag
    if modified:
        headers["If-Modified-Since"] = modified
    started = time.monotonic()
    for _ in range(5):
        url = public_url(url, allowed_hosts)
        remaining = timeout - (time.monotonic() - started)
        if remaining <= 0:
            raise FetchError("fetch_timeout")
        try:
            status, metadata, body = _once(url, headers, remaining)
        except FetchError:
            raise
        except (OSError, ValueError, http.client.HTTPException):
            raise FetchError("network_failure") from None
        if status in (301, 302, 303, 307, 308):
            location = metadata.get("location")
            if not location:
                raise FetchError("invalid_redirect")
            url = urljoin(url, location)
            continue
        if status == 304:
            return Fetched(url, "", status, metadata.get("etag"), metadata.get("last-modified"))
        if status == 404 and allow_missing:
            return Fetched(url, "", status)
        if status != 200:
            retry = metadata.get("retry-after", "3600")
            raise FetchError("blocked" if status in (401, 403, 429) else f"http_{status}", int(retry) if retry.isdigit() else 3600)
        content_type = metadata.get("content-type", "").lower()
        if not any(kind in content_type for kind in ("text/", "json", "xml")):
            raise FetchError("unsupported_content_type")
        return Fetched(url, body.decode("utf-8", errors="replace"), status, metadata.get("etag"), metadata.get("last-modified"), metadata)
    raise FetchError("redirect_limit")


_robots: dict[str, tuple[float, RobotFileParser]] = {}


def permitted_fetch(url, allowed_hosts, **kwargs):
    url = public_url(url, allowed_hosts)
    parsed = urlsplit(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    cached = _robots.get(origin)
    if not cached or time.monotonic() - cached[0] > 3600:
        response = fetch(origin + "/robots.txt", allowed_hosts, allow_missing=True)
        parser = RobotFileParser()
        parser.parse(response.text.splitlines())
        _robots[origin] = (time.monotonic(), parser)
    else:
        parser = cached[1]
    if not parser.can_fetch(USER_AGENT, url):
        raise FetchError("robots_disallowed", 86400)
    delay = parser.crawl_delay(USER_AGENT) or parser.crawl_delay("*") or 1
    if delay > 30:
        raise FetchError("robots_crawl_delay_requires_manual_fetch", 86400)
    time.sleep(max(1, delay))
    return fetch(url, allowed_hosts, **kwargs)
