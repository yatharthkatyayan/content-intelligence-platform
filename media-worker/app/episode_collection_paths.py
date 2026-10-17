"""Stable, human-readable Windows collection directories by series/episode.

Internal sourceContent IDs, revisions and creative-mode names belong in
manifests/metadata, NOT in episode folder names visible to the user.
Applies to approved recaps and highlights; original render files remain under
generated/videos until separately accepted for collection.
"""
from __future__ import annotations

import re
from typing import Literal

MEDIA_COLLECTIONS: tuple[str, str] = ("recaps", "highlights")


def episode_folder_name(anime_title: str, season: int, episode: int) -> str:
    if (
        not isinstance(anime_title, str)
        or not re.fullmatch(r"[A-Za-z0-9]+(?: [A-Za-z0-9]+)*", anime_title)
        or len(anime_title) > 60
        or type(season) is not int
        or type(episode) is not int
        or not (1 <= season <= 99)
        or not (1 <= episode <= 999)
    ):
        raise ValueError("Expected safe anime title, season 1..99, episode 1..999")
    return f"{anime_title} - Season {season:02d} - Episode {episode:02d}"


def media_collection_relative_path(
    collection: Literal["recaps", "highlights"],
    anime_title: str,
    season: int,
    episode: int,
) -> str:
    if collection not in MEDIA_COLLECTIONS:
        raise ValueError("Expected recaps or highlights collection")
    return (
        f"generated/{collection}/"
        f"{episode_folder_name(anime_title, season, episode)}"
    )
