"""Native geometry-based feathered AMV V3 reveals, NOT person rotoscoping.

Uses FFmpeg GEQ to modulate an incoming shot's alpha channel based on
presentation-local frame clock, with eased, independently animated entry/exit.
Works with actor video input 1..N muted; audio is always from parent source.
"""
from __future__ import annotations
from .amv_v3_editorial import V3EditorialEvidence

MASK_STYLES = frozenset({
    "MASK_REVEAL_LEFT", "MASK_REVEAL_RIGHT",
    "MASK_DIAGONAL_LEFT", "MASK_DIAGONAL_RIGHT",
})


def _smooth(x: str) -> str:
    p = f"min(1,max(0,({x})))"
    return f"(({p})*({p})*({p})*(10+({p})*(-15+6*({p}))))"


def feather_mask_graph(
    input_label: str,
    *,
    local_duration: float,
    entry_seconds: float,
    exit_seconds: float,
    style: str,
    softness_px: int = 40,
    diagonal_slope: float = 0.22,
) -> str:
    """Return comma-chain after source label with valid 1080 square RGBA mask.

    Both entrance and exit are actually masked; no rigid full-frame rectangle.
    This is geometry-driven—not an object-segmentation or tracking claim.
    """
    if style not in MASK_STYLES:
        raise ValueError("Unsupported V3 feather mask")
    if not (12 <= softness_px <= 85):
        raise ValueError("Feather mask edge softness must be 12–85px")
    if not (0.0 <= diagonal_slope <= .35):
        raise ValueError("Mask tilt must be within 0..0.35")
    if local_duration < entry_seconds + exit_seconds + .12:
        raise ValueError("Masked reaction needs visible hold")
    if entry_seconds <= 0 or exit_seconds <= 0:
        raise ValueError("Mask entry/exit times must be positive")

    slope = diagonal_slope if "DIAGONAL" in style else 0.0
    f = softness_px
    # For LEFT, reveal grows from left side as the edge travels +X.
    # For RIGHT, distance is measured from the right side.
    dx = "X" if style.endswith("LEFT") else "(W-X)"
    coord = f"({dx}-{slope:.4f}*(Y-H/2))"
    extent = f"(W+2*{f}+{slope:.4f}*H)"
    max_slope = f"({slope:.4f}*H/2)"
    intro = _smooth(f"t/{entry_seconds:.6f}")
    outro = f"(1-{_smooth(f'(t-{local_duration-exit_seconds:.6f})/{exit_seconds:.6f}')})"
    def alpha(progress: str):
        front = f"({extent}*({progress})-{f}-{max_slope})"
        return f"clip((({front})-{coord})/{f},0,1)"
    # 255 in center, smooth feather at moving diagonal edge, zero at exit.
    value = f"255*min({alpha(intro)},{alpha(outro)})"
    return (
        f"{input_label}format=yuva444p,"
        "geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
        f"a='{value}'"
    )
