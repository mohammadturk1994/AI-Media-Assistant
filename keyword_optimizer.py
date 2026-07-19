from __future__ import annotations

from typing import Iterable

from models import MediaAnalysis

from normalization import normalize_keywords


# Words that add little commercial search value.
# We can expand this over time.
WEAK_KEYWORDS = {
    "image",
    "photo",
    "photography",
    "picture",
    "background",
    "wallpaper",
    "stock",
    "copyspace",
    "copy space",
}


def _score_keyword(
    keyword: str,
    analysis: MediaAnalysis,
) -> int:

    score = 0

    keyword = keyword.lower()

    if analysis.main_subject:
        if keyword in analysis.main_subject.lower():
            score += 100

    if analysis.location:
        if keyword in analysis.location.lower():
            score += 90

    if analysis.area:
        if keyword in analysis.area.lower():
            score += 85

    if analysis.camera_type:
        if keyword in analysis.camera_type.lower():
            score += 80

    if analysis.camera_movement:
        if keyword in analysis.camera_movement.lower():
            score += 80

    if analysis.time_of_day:
        if keyword in analysis.time_of_day.lower():
            score += 70

    if analysis.season:
        if keyword in analysis.season.lower():
            score += 70

    return score


def _remove_weak_keywords(
    keywords: list[str],
) -> list[str]:

    result = []

    for keyword in keywords:

        if keyword in WEAK_KEYWORDS:
            continue

        result.append(keyword)

    return result


def _deduplicate_concepts(
    keywords: list[str],
) -> list[str]:
    """
    Placeholder for future semantic duplicate removal.

    Example:
        coast
        coastline

    Eventually only the strongest concept will remain.

    For now we simply return the list unchanged.
    """

    return keywords


def optimize_keywords(
    keywords: Iterable[str],
    analysis: MediaAnalysis,
) -> list[str]:

    # Stage 1
    keywords = normalize_keywords(
        list(keywords)
    )

    # Stage 2
    keywords = _remove_weak_keywords(
        keywords
    )

        # Stage 3
    keywords = _deduplicate_concepts(
        keywords
    )

    keywords = sorted(
        keywords,
        key=lambda keyword: _score_keyword(
            keyword,
            analysis,
        ),
        reverse=True,
    )

    return keywords