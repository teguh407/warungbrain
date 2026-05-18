"""Riset kompetitor: pull listings dari Tokopedia + Shopee."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.config import settings
from src.schemas import Listing, MarketSummary
from src.tools.aggregation import summarize_listings
from src.tools.scout_backends import search_shopee, search_tokopedia


class CompetitorScoutAgent(BaseAgent):
    """Scrape kompetitor listings dari marketplace ID utama.

    Rule-based, no LLM call by default. Cost-efficient — kita reserve
    LLM untuk reasoning step (pricing, content, CS).
    """

    name = "competitor_scout"

    def run(self, product: str) -> tuple[list[Listing], MarketSummary]:
        listings: list[Listing] = []
        seen_urls: set[str] = set()

        if settings.enable_tokopedia:
            for l in search_tokopedia(product, settings.max_listings_per_source):
                if l.url in seen_urls:
                    continue
                seen_urls.add(l.url)
                listings.append(l)

        if settings.enable_shopee:
            for l in search_shopee(product, settings.max_listings_per_source):
                if l.url in seen_urls:
                    continue
                seen_urls.add(l.url)
                listings.append(l)

        summary = summarize_listings(listings)
        return listings, summary
