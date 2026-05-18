"""Aggregation helpers — turn raw listings into a MarketSummary."""

from __future__ import annotations

import statistics

from src.schemas import Listing, MarketSummary


def summarize_listings(listings: list[Listing]) -> MarketSummary:
    """Compute median/min/max/avg-rating over a set of listings."""
    if not listings:
        return MarketSummary(
            competitor_count=0,
            median_price=0,
            min_price=0,
            max_price=0,
            avg_rating=None,
        )
    prices = [l.price_idr for l in listings if l.price_idr]
    ratings = [l.rating for l in listings if l.rating is not None]
    return MarketSummary(
        competitor_count=len(listings),
        median_price=int(statistics.median(prices)) if prices else 0,
        min_price=min(prices) if prices else 0,
        max_price=max(prices) if prices else 0,
        avg_rating=round(sum(ratings) / len(ratings), 2) if ratings else None,
    )
