"""Marketplace scout backends.

Tokopedia and Shopee are heavily anti-bot. Default strategy: site-scoped
DuckDuckGo search returns titles + URLs reliably without proxies. Direct
fetch attempts are kept as a best-effort fallback for richer data and
fail gracefully when blocked.
"""

from __future__ import annotations

import re

import httpx
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

from src.schemas import Listing

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 WarungBrain/0.1"
)

PRICE_PATTERNS = [
    re.compile(r"Rp\s*([\d.,]+)", re.IGNORECASE),
    re.compile(r"IDR\s*([\d.,]+)", re.IGNORECASE),
    re.compile(r"\b(\d{2,3}[.,]\d{3})\b"),
]


def _parse_price_idr(text: str) -> int | None:
    """Extract IDR price from arbitrary text. Handles 'Rp 45.000', '45,000', etc."""
    if not text:
        return None
    for pat in PRICE_PATTERNS:
        m = pat.search(text)
        if m:
            digits = re.sub(r"[^\d]", "", m.group(1))
            if digits:
                try:
                    val = int(digits)
                    if 1000 <= val <= 100_000_000:
                        return val
                except ValueError:
                    pass
    return None


def _ddg_site_search(query: str, site: str, max_results: int) -> list[dict]:
    try:
        with DDGS() as ddgs:
            return list(ddgs.text(f"site:{site} {query}", max_results=max_results))
    except Exception:
        return []


def search_tokopedia(query: str, max_results: int = 10) -> list[Listing]:
    """Site-scoped DuckDuckGo search for Tokopedia listings."""
    out: list[Listing] = []
    for r in _ddg_site_search(query, "tokopedia.com", max_results):
        url = r.get("href") or r.get("url") or ""
        title = (r.get("title") or "").strip()
        body = r.get("body") or ""
        if "/p/" not in url and "/produk/" not in url and "tokopedia.com/" not in url:
            continue
        price = _parse_price_idr(title) or _parse_price_idr(body)
        if not price:
            continue
        out.append(
            Listing(
                title=title[:200],
                price_idr=price,
                url=url,
                source="tokopedia",
            )
        )
    return out


def search_shopee(query: str, max_results: int = 10) -> list[Listing]:
    """Site-scoped DuckDuckGo search for Shopee listings."""
    out: list[Listing] = []
    for r in _ddg_site_search(query, "shopee.co.id", max_results):
        url = r.get("href") or r.get("url") or ""
        title = (r.get("title") or "").strip()
        body = r.get("body") or ""
        price = _parse_price_idr(title) or _parse_price_idr(body)
        if not price:
            continue
        out.append(
            Listing(
                title=title[:200],
                price_idr=price,
                url=url,
                source="shopee",
            )
        )
    return out


def fetch_listing_detail(listing: Listing, timeout: float = 8.0) -> Listing:
    """Best-effort enrichment of a listing with rating/seller. Silent on failure."""
    try:
        with httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        ) as client:
            r = client.get(listing.url)
            if r.status_code != 200:
                return listing
            soup = BeautifulSoup(r.text, "html.parser")
            text = soup.get_text(" ", strip=True)
            rating_match = re.search(r"\b([1-5]\.\d)\s*(?:bintang|stars?|/5)", text, re.I)
            if rating_match:
                listing.rating = float(rating_match.group(1))
            return listing
    except Exception:
        return listing
