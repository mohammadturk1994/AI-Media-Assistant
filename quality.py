from config import (
    MAX_DESCRIPTION_LENGTH,
    MAX_KEYWORDS,
    MAX_TITLE_LENGTH,
)

from models import (
    MediaAnalysis,
    Metadata,
)


def _unique(
    values: list[str],
) -> list[str]:

    result = []
    seen = set()

    for value in values:

        value = str(value).strip()

        if not value:
            continue

        key = value.lower()

        if key in seen:
            continue

        seen.add(key)
        result.append(value)

    return result


def validate_metadata(
    metadata: Metadata,
    analysis: MediaAnalysis,
) -> Metadata:

    # --------------------------
    # Clean structured fields
    # --------------------------

    metadata.location = metadata.location.strip()
    metadata.subject = metadata.subject.strip()
    metadata.view = metadata.view.strip()
    metadata.time = metadata.time.strip()
    metadata.season = metadata.season.strip()

    # --------------------------
    # Clean human-readable fields
    # --------------------------

    metadata.title = (
        metadata.title.strip()
        [:MAX_TITLE_LENGTH]
    )

    metadata.description = (
        metadata.description.strip()
        [:MAX_DESCRIPTION_LENGTH]
    )

    metadata.keywords = _unique(
        metadata.keywords
    )[:MAX_KEYWORDS]

    # --------------------------
    # Editorial detection
    # --------------------------

    if (
        analysis.text_visible
        or analysis.logos_visible
        or analysis.recognizable_people
    ):

        metadata.editorial = True

        if not metadata.editorial_reason:

            reasons = []

            if analysis.recognizable_people:
                reasons.append(
                    "recognizable people"
                )

            if analysis.logos_visible:
                reasons.append(
                    "visible logos"
                )

            if analysis.text_visible:
                reasons.append(
                    "visible text"
                )

            metadata.editorial_reason = (
                "Automatically classified as editorial due to "
                + ", ".join(reasons)
                + "."
            )

    # --------------------------
    # Quality score
    # --------------------------

    score = 100
    issues = []

    if not metadata.location:
        score -= 5
        issues.append("Location missing")

    if not metadata.subject:
        score -= 10
        issues.append("Subject missing")

    if not metadata.view:
        score -= 5
        issues.append("View missing")

    if not metadata.time:
        score -= 5
        issues.append("Time of day missing")

    if len(metadata.title) < 30:
        score -= 10
        issues.append("Title is short")

    if len(metadata.description) < 80:
        score -= 10
        issues.append("Description is short")

    if len(metadata.keywords) < 35:
        score -= 15
        issues.append(
            f"Only {len(metadata.keywords)} keywords"
        )

    if len(metadata.keywords) > MAX_KEYWORDS:
        score -= 10
        issues.append("Too many keywords")

    if metadata.editorial and not metadata.editorial_reason:
        score -= 5
        issues.append("Editorial reason missing")

    metadata.quality_score = max(score, 0)
    metadata.quality_issues = issues

    return metadata