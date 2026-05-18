"""Strategi harga 3-tier: agresif / balance / premium."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.config import settings
from src.schemas import MarketSummary, PricingPlan, PricingTier


class PricingStrategistAgent(BaseAgent):
    """Generate harga rekomendasi berdasarkan market summary + asumsi HPP.

    Output 3 tier:
    - agresif:  agresif rebut market share, margin tipis
    - balance:  sweet-spot dekat median
    - premium:  positioning kualitas, margin tebal
    """

    name = "pricing_strategist"
    system_prompt = (
        "Lo adalah pricing strategist UMKM Indonesia. Tugas: kasih 3 tier "
        "rekomendasi harga (agresif, balance, premium) berdasarkan market summary "
        "dan asumsi HPP. Setiap tier kasih: harga (integer IDR), margin_pct (float), "
        "rationale (1-2 kalimat casual lo/gue, kasih reasoning kompetitif).\n\n"
        "Aturan:\n"
        "- Harga harus realistic dan cuma integer (tanpa desimal)\n"
        "- agresif < balance < premium\n"
        "- agresif harus di bawah median market\n"
        "- premium harus di atas median, gak lebih dari max\n"
        "- margin_pct dihitung: ((harga - hpp) / harga) * 100\n\n"
        'Respond as JSON: {"agresif": {"harga": int, "margin_pct": float, "rationale": str}, '
        '"balance": {...}, "premium": {...}}'
    )

    def run(
        self, product: str, summary: MarketSummary, hpp_idr: int | None = None
    ) -> PricingPlan:
        # default HPP = 40% dari median market kalau user gak ngasih
        if hpp_idr is None:
            hpp_idr = int((summary.median_price or 50000) * settings.default_hpp_ratio)

        prompt = (
            f"Produk: {product}\n"
            f"Market summary:\n"
            f"- Jumlah kompetitor: {summary.competitor_count}\n"
            f"- Harga min: Rp {summary.min_price:,}\n"
            f"- Harga median: Rp {summary.median_price:,}\n"
            f"- Harga max: Rp {summary.max_price:,}\n"
            f"- Rating rata-rata: {summary.avg_rating or 'n/a'}\n"
            f"HPP asumsi: Rp {hpp_idr:,}\n\n"
            "Generate 3-tier pricing plan."
        )

        try:
            data = self._chat(prompt, json_mode=True)
        except Exception:
            data = self._fallback(summary, hpp_idr)

        return PricingPlan(
            agresif=self._tier(data.get("agresif", {})),
            balance=self._tier(data.get("balance", {})),
            premium=self._tier(data.get("premium", {})),
        )

    @staticmethod
    def _tier(d: dict) -> PricingTier:
        return PricingTier(
            harga=int(d.get("harga", 0) or 0),
            margin_pct=float(d.get("margin_pct", 0) or 0.0),
            rationale=str(d.get("rationale", "") or ""),
        )

    @staticmethod
    def _fallback(summary: MarketSummary, hpp_idr: int) -> dict:
        med = summary.median_price or hpp_idr * 2
        agresif = max(int(med * 0.85), hpp_idr + 1)
        balance = med
        premium = int((summary.max_price or med * 1.5))
        return {
            "agresif": {
                "harga": agresif,
                "margin_pct": round((agresif - hpp_idr) / max(agresif, 1) * 100, 1),
                "rationale": "Fallback rule-based (LLM tidak tersedia).",
            },
            "balance": {
                "harga": balance,
                "margin_pct": round((balance - hpp_idr) / max(balance, 1) * 100, 1),
                "rationale": "Posisi dekat median pasar.",
            },
            "premium": {
                "harga": premium,
                "margin_pct": round((premium - hpp_idr) / max(premium, 1) * 100, 1),
                "rationale": "Positioning premium di atas median.",
            },
        }
