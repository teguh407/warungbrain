"""Shared Pydantic message types passed between agents."""

from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class Listing(BaseModel):
    """One competitor product listing scraped from a marketplace."""

    title: str
    price_idr: int
    rating: float | None = None
    reviews: int | None = None
    seller: str | None = None
    url: str
    source: str  # "tokopedia" | "shopee" | "web"


class MarketSummary(BaseModel):
    """Aggregated stats over all retrieved listings."""

    competitor_count: int
    median_price: int
    min_price: int
    max_price: int
    avg_rating: float | None = None


class PricingTier(BaseModel):
    """One pricing recommendation."""

    harga: int
    margin_pct: float
    rationale: str


class PricingPlan(BaseModel):
    """Three-tier pricing strategy: aggressive / balance / premium."""

    agresif: PricingTier
    balance: PricingTier
    premium: PricingTier


class ContentBundle(BaseModel):
    """Generated marketing content for one product."""

    captions_ig: list[str] = Field(default_factory=list)
    captions_tiktok: list[str] = Field(default_factory=list)
    deskripsi_produk: str = ""


class CSReplies(BaseModel):
    """WhatsApp customer-service templates keyed by intent."""

    tanya_harga: str = ""
    tanya_stok: str = ""
    tanya_ongkir: str = ""
    nego: str = ""
    complain_size: str = ""
    refund: str = ""
    promo: str = ""
    follow_up: str = ""


class Bundle(BaseModel):
    """Full output of a WarungBrain run."""

    product: str
    market_summary: MarketSummary
    listings: list[Listing] = Field(default_factory=list)
    pricing: PricingPlan
    content: ContentBundle
    cs_replies: CSReplies
    generated_at: datetime = Field(default_factory=datetime.utcnow)
