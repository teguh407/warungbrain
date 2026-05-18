"""End-to-end demo. Butuh MIMO_API_KEY valid di .env."""

from src.orchestrator import run_warungbrain


if __name__ == "__main__":
    bundle = run_warungbrain("kaos polos cotton combed 30s")
    print("Median price:", bundle.market_summary.median_price)
    print("Balance tier:", bundle.pricing.balance.harga)
    print("Sample IG caption:", bundle.content.captions_ig[:1])
