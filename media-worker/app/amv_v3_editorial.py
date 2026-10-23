"""Verified scene semantics for AMV V3 motion decisions.

An AI Creative Director supplies evidence and selects candidates; deterministic
application code resolves safe transition vocabulary. No screenshot-analysis,
face detection, source rights or actor identity is inferred from raw coordinates.
"""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, model_validator

Beat = Literal[
    "DIALOGUE_REACTION", "POWER_REVEAL", "ACTION_IMPACT",
    "MEMORY", "OBJECT_REVEAL", "EMOTIONAL_HOLD", "COMEDIC_PAYOFF",
]
Direction = Literal["STILL", "LEFT", "RIGHT", "UP", "DOWN"]
Style = Literal[
    "SOFT_DISSOLVE", "ZOOM_BRIDGE", "MATCH_MOTION", "SLIDE_LEFT",
    "SLIDE_RIGHT", "BLUR_DISSOLVE", "MASK_REVEAL_LEFT",
    "MASK_REVEAL_RIGHT", "MASK_DIAGONAL_LEFT", "MASK_DIAGONAL_RIGHT",
]


class V3VerifiedFocus(BaseModel):
    """Verified normalized point on a cropped 1080-square source frame."""
    x: float = Field(ge=.15, le=.85)
    y: float = Field(default=.50, ge=.15, le=.85)
    evidence: Literal["HUMAN_VERIFIED", "SOURCE_FRAME_VERIFIED"]


class V3EditorialEvidence(BaseModel):
    """Small, audit-friendly contract for chosen character/reaction shot."""
    beat: Beat
    outgoingMotion: Direction = "STILL"
    incomingMotion: Direction = "STILL"
    outgoingFocus: V3VerifiedFocus | None = None
    incomingFocus: V3VerifiedFocus | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    # For geometric wipe, editor explicitly confirms an appropriate reveal.
    permitGeometricMask: bool = False
    comment: str = Field(min_length=6, max_length=450)

    @model_validator(mode="after")
    def validate_focus_pair(self):
        if (self.outgoingFocus is None) != (self.incomingFocus is None):
            raise ValueError("AMV V3 reaction match needs verified focus on BOTH shots")
        if self.permitGeometricMask and self.beat not in {
            "OBJECT_REVEAL", "POWER_REVEAL",
        }:
            raise ValueError("Geometric mask requires a verified object or power reveal")
        return self


def pick_safe_style(e: V3EditorialEvidence) -> Style:
    """Conservative reproducible selection; no random effect roulette."""
    if e.confidence < .80:
        return "SOFT_DISSOLVE"
    if e.beat in ("EMOTIONAL_HOLD", "MEMORY", "COMEDIC_PAYOFF"):
        return "SOFT_DISSOLVE"
    if e.beat in ("OBJECT_REVEAL", "POWER_REVEAL") and e.permitGeometricMask:
        if e.incomingMotion == "RIGHT":
            return "MASK_REVEAL_RIGHT"
        if e.incomingMotion == "LEFT":
            return "MASK_REVEAL_LEFT"
        # An editor can opt into more complex diagonal masks explicitly.
        return "ZOOM_BRIDGE"
    if (
        e.outgoingFocus is not None
        and e.incomingFocus is not None
        and abs(e.outgoingFocus.x - e.incomingFocus.x) <= .09
        and abs(e.outgoingFocus.y - e.incomingFocus.y) <= .09
        and e.beat == "DIALOGUE_REACTION"
    ):
        return "MATCH_MOTION"
    if e.beat == "DIALOGUE_REACTION":
        return "ZOOM_BRIDGE"
    if e.beat == "ACTION_IMPACT":
        if e.outgoingMotion == e.incomingMotion == "LEFT":
            return "SLIDE_LEFT"
        if e.outgoingMotion == e.incomingMotion == "RIGHT":
            return "SLIDE_RIGHT"
        return "ZOOM_BRIDGE"
    return "ZOOM_BRIDGE"
