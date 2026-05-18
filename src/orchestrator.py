"""Pipeline coordinator yang nyambungin 4 agent jadi satu run."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.agents import (
    CompetitorScoutAgent,
    ContentCreatorAgent,
    CSAutoReplyAgent,
    PricingStrategistAgent,
)
from src.config import settings
from src.schemas import Bundle

console = Console()


def run_warungbrain(
    product: str,
    hpp_idr: int | None = None,
    output_dir: str | None = None,
    save: bool = True,
) -> Bundle:
    """Jalankan full 4-agent pipeline.

    Args:
        product: Nama produk yang mau diriset.
        hpp_idr: HPP real lo dalam IDR (optional). Default: 40% dari median market.
        output_dir: Folder output. Default: ./out
        save: Kalau True, dump bundle ke JSON.

    Returns:
        Bundle berisi market summary, pricing, content, dan CS replies.
    """
    out_root = Path(output_dir or settings.output_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    scout = CompetitorScoutAgent()
    pricing_agent = PricingStrategistAgent()
    content_agent = ContentCreatorAgent()
    cs_agent = CSAutoReplyAgent()

    console.print(f"\n[bold cyan]🏪 WarungBrain[/bold cyan]  ·  {product}\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=False,
    ) as progress:
        t1 = progress.add_task("[1/4] 🕵️  Riset kompetitor", total=None)
        listings, summary = scout.run(product)
        progress.update(t1, description=f"[1/4] ✓ {summary.competitor_count} listing terkumpul")
        progress.stop_task(t1)

        t2 = progress.add_task("[2/4] 💰 Hitung strategi harga", total=None)
        pricing = pricing_agent.run(product, summary, hpp_idr=hpp_idr)
        progress.update(t2, description="[2/4] ✓ 3 tier (agresif/balance/premium)")
        progress.stop_task(t2)

        t3 = progress.add_task("[3/4] ✍️  Bikin konten", total=None)
        content = content_agent.run(product, summary, pricing)
        progress.update(
            t3,
            description=(
                f"[3/4] ✓ {len(content.captions_ig)} IG + "
                f"{len(content.captions_tiktok)} TikTok caption"
            ),
        )
        progress.stop_task(t3)

        t4 = progress.add_task("[4/4] 💬 Generate balasan CS", total=None)
        cs_replies = cs_agent.run(product, pricing)
        progress.update(t4, description="[4/4] ✓ 8 reply template")
        progress.stop_task(t4)

    bundle = Bundle(
        product=product,
        market_summary=summary,
        listings=listings,
        pricing=pricing,
        content=content,
        cs_replies=cs_replies,
    )

    if save:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        path = out_root / f"bundle-{stamp}.json"
        path.write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
        console.print(f"\n[bold green]📦 Bundle siap →[/bold green] {path}\n")

    return bundle


__all__ = ["run_warungbrain"]


if __name__ == "__main__":  # pragma: no cover
    import sys

    p = " ".join(sys.argv[1:]) or "kaos polos cotton combed 30s"
    b = run_warungbrain(p)
    print(json.dumps(b.model_dump(mode="json"), indent=2, default=str))
