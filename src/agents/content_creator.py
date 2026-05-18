"""Content creator: caption IG/TikTok + deskripsi produk."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.schemas import ContentBundle, MarketSummary, PricingPlan


class ContentCreatorAgent(BaseAgent):
    """Generate konten marketing siap-post.

    Output 5 caption Instagram + 5 caption TikTok (hook-driven, viral-ready)
    + 1 deskripsi produk SEO-friendly siap paste ke marketplace.
    """

    name = "content_creator"
    system_prompt = (
        "Lo adalah content creator UMKM Indonesia. Bahasa: casual, conversion-first, "
        "campur Indonesia + bahasa gaul. Pakai hook kuat di kalimat pertama.\n\n"
        "Tugas: kasih konten lengkap untuk produk yang lo dapet:\n"
        "- 5 caption Instagram (max 200 char, ada CTA, 3-5 hashtag relevan)\n"
        "- 5 caption TikTok (max 100 char, hook viral, satu hashtag aja)\n"
        "- 1 deskripsi produk untuk listing marketplace "
        "(150-300 kata, format: hook → fitur → benefit → spesifikasi → CTA)\n\n"
        "Aturan:\n"
        "- Tonjolkan harga kalau kompetitif\n"
        "- Tonjolkan kualitas kalau premium\n"
        "- Jangan pake klaim bohong / bombastis / superlative\n"
        '- Output JSON: {"captions_ig": [str, ...], "captions_tiktok": [str, ...], "deskripsi_produk": str}'
    )

    def run(
        self, product: str, summary: MarketSummary, pricing: PricingPlan
    ) -> ContentBundle:
        prompt = (
            f"Produk: {product}\n"
            f"Posisi market: median Rp {summary.median_price:,}, "
            f"jumlah kompetitor {summary.competitor_count}\n"
            f"Harga rekomendasi (balance tier): Rp {pricing.balance.harga:,}\n"
            f"Margin balance tier: {pricing.balance.margin_pct:.1f}%\n\n"
            "Generate konten."
        )
        try:
            data = self._chat(prompt, json_mode=True)
        except Exception:
            data = {}
        return ContentBundle(
            captions_ig=[str(c) for c in (data.get("captions_ig") or [])][:5],
            captions_tiktok=[str(c) for c in (data.get("captions_tiktok") or [])][:5],
            deskripsi_produk=str(data.get("deskripsi_produk") or ""),
        )
