"""CLI entrypoint: ``python -m src.main "nama produk"``."""

from __future__ import annotations

import argparse
import sys

from src.config import settings
from src.orchestrator import run_warungbrain


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="warungbrain",
        description="Multi-agent AI assistant untuk UMKM online sellers.",
    )
    parser.add_argument("product", nargs="+", help="Nama produk yang mau diriset.")
    parser.add_argument(
        "--hpp",
        type=int,
        default=None,
        help="HPP real dalam IDR (optional). Default: 40%% dari median market.",
    )
    parser.add_argument(
        "--out",
        default=settings.output_dir,
        help="Output directory (default: ./out).",
    )
    args = parser.parse_args(argv)

    if settings.mimo_api_key.startswith("sk-placeholder"):
        print(
            "⚠️  MIMO_API_KEY belum di-set. Copy .env.example ke .env, isi key lo dulu.",
            file=sys.stderr,
        )
        return 2

    product = " ".join(args.product).strip()
    run_warungbrain(product, hpp_idr=args.hpp, output_dir=args.out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
