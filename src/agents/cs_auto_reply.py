"""CS auto-reply: balasan WhatsApp template untuk 8 intent umum."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.schemas import CSReplies, PricingPlan


class CSAutoReplyAgent(BaseAgent):
    """Generate 8 balasan WhatsApp siap-paste untuk intent umum customer UMKM.

    Intent yang di-cover:
    - tanya_harga, tanya_stok, tanya_ongkir, nego, complain_size, refund, promo, follow_up
    """

    name = "cs_auto_reply"
    system_prompt = (
        "Lo adalah customer service UMKM Indonesia. Bahasa: ramah, tegas, casual "
        "tapi sopan. Hindari kalimat formal. Pakai 'Kak' untuk nyapa customer.\n\n"
        "Tugas: kasih 8 balasan WhatsApp template untuk intent berikut:\n"
        "- tanya_harga, tanya_stok, tanya_ongkir, nego, complain_size, refund, promo, follow_up\n\n"
        "Aturan:\n"
        "- Setiap reply max 2-3 kalimat\n"
        "- Sertakan placeholder seperti {nama}, {ongkir}, {harga} kalau perlu\n"
        "- Reply 'nego' harus tetap profitable, jangan kasih diskon agresif\n"
        "- Reply 'refund' harus jelas SOP-nya\n"
        '- Output JSON dengan key persis: {"tanya_harga": str, "tanya_stok": str, '
        '"tanya_ongkir": str, "nego": str, "complain_size": str, "refund": str, '
        '"promo": str, "follow_up": str}'
    )

    def run(self, product: str, pricing: PricingPlan) -> CSReplies:
        prompt = (
            f"Produk: {product}\n"
            f"Harga jual (balance tier): Rp {pricing.balance.harga:,}\n"
            f"Harga minimal nego (= agresif tier): Rp {pricing.agresif.harga:,}\n\n"
            "Generate 8 reply template."
        )
        try:
            data = self._chat(prompt, json_mode=True)
        except Exception:
            data = {}
        return CSReplies(
            tanya_harga=str(data.get("tanya_harga", "") or ""),
            tanya_stok=str(data.get("tanya_stok", "") or ""),
            tanya_ongkir=str(data.get("tanya_ongkir", "") or ""),
            nego=str(data.get("nego", "") or ""),
            complain_size=str(data.get("complain_size", "") or ""),
            refund=str(data.get("refund", "") or ""),
            promo=str(data.get("promo", "") or ""),
            follow_up=str(data.get("follow_up", "") or ""),
        )
