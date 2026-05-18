"""FastAPI server: WarungBrain sebagai REST service."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.orchestrator import run_warungbrain
from src.schemas import Bundle

app = FastAPI(
    title="WarungBrain API",
    description="Multi-agent AI assistant untuk UMKM Indonesia.",
    version="0.1.0",
)


class GenerateRequest(BaseModel):
    """Request body for /generate."""

    product: str = Field(..., description="Nama produk yang mau diriset.")
    hpp_idr: int | None = Field(
        None,
        description="HPP real dalam IDR. Default: 40% dari median market.",
    )


@app.get("/", tags=["meta"])
def root() -> dict:
    return {
        "name": "WarungBrain",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


@app.post("/generate", response_model=Bundle, tags=["pipeline"])
def generate(req: GenerateRequest) -> Bundle:
    """Run the full 4-agent pipeline for one product.

    Returns a complete Bundle with market summary, 3-tier pricing,
    marketing content, and 8 CS reply templates.
    """
    if not req.product.strip():
        raise HTTPException(status_code=400, detail="product wajib diisi")
    try:
        return run_warungbrain(req.product.strip(), hpp_idr=req.hpp_idr, save=False)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"pipeline error: {e}") from e
