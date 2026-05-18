"""Smoke tests yang gak butuh network atau LLM."""

from __future__ import annotations

from src.schemas import Listing, MarketSummary, PricingTier
from src.tools.aggregation import summarize_listings
from src.tools.scout_backends import _parse_price_idr


def test_parse_price_idr_handles_rp_format():
    assert _parse_price_idr("Rp 45.000") == 45000
    assert _parse_price_idr("Rp45,000") == 45000
    assert _parse_price_idr("IDR 89.000") == 89000


def test_parse_price_idr_returns_none_for_garbage():
    assert _parse_price_idr("") is None
    assert _parse_price_idr("free") is None


def test_summarize_listings_empty():
    s = summarize_listings([])
    assert s.competitor_count == 0
    assert s.median_price == 0


def test_summarize_listings_basic():
    listings = [
        Listing(title="A", price_idr=30000, url="u1", source="tokopedia", rating=4.5),
        Listing(title="B", price_idr=45000, url="u2", source="shopee", rating=4.8),
        Listing(title="C", price_idr=60000, url="u3", source="tokopedia"),
    ]
    s = summarize_listings(listings)
    assert s.competitor_count == 3
    assert s.median_price == 45000
    assert s.min_price == 30000
    assert s.max_price == 60000
    assert s.avg_rating == 4.65


def test_pricing_tier_validates_int_harga():
    t = PricingTier(harga=49000, margin_pct=35.0, rationale="balance")
    assert t.harga == 49000
    assert isinstance(t.harga, int)


def test_market_summary_optional_rating():
    s = MarketSummary(
        competitor_count=1, median_price=10, min_price=10, max_price=10, avg_rating=None
    )
    assert s.avg_rating is None
