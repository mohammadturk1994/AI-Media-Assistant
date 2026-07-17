from __future__ import annotations

from dataclasses import dataclass, field
import re
from models import Metadata


@dataclass(slots=True)
class QualityReport:

    score: int = 100

    filename_ok: bool = True

    title_ok: bool = True

    description_ok: bool = True

    keywords_ok: bool = True

    commercial_ok: bool = True

    metadata_ok: bool = True

    warnings: list[str] = field(
        default_factory=list
    )

    suggestions: list[str] = field(
        default_factory=list
    )


class MetadataQualityEngine:

    def evaluate(
        self,
        metadata: Metadata,
    ) -> QualityReport:

        report = QualityReport()

        self._check_title(
            metadata,
            report,
        )

        self._check_description(
            metadata,
            report,
        )

        self._check_keywords(
            metadata,
            report,
        )

        self._generate_suggestions(
            metadata,
            report,
        )

        return report

        return report

    def _generate_suggestions(
        self,
        metadata: Metadata,
        report: QualityReport,
    ):

        if report.score >= 95:

            report.suggestions.append(
                "Metadata is ready for stock submission."
            )

        if len(metadata.title) < 40:

            report.suggestions.append(
                "Consider a slightly more descriptive title."
            )

        if len(metadata.description) < 80:

            report.suggestions.append(
                "A longer description may improve discoverability."
            )

        if len(metadata.keywords) < 45:

            report.suggestions.append(
                "Adding more relevant keywords could improve search ranking."
            )

        if metadata.location:

            report.suggestions.append(
                "Location information is present."
            )

        if metadata.subject:

            report.suggestions.append(
                "Subject is clearly identified."
            )


    def optimize(
        self,
        metadata: Metadata,
    ) -> Metadata:

        metadata.keywords = self._optimize_keywords(
            metadata.keywords
        )

        metadata.keywords = self._rank_keywords(
            metadata
        )

        return metadata

    def _optimize_keywords(
        self,
        keywords: list[str],
    ) -> list[str]:

        weak_words = {

            "beautiful",
            "amazing",
            "nice",
            "awesome",
            "great",
            "gorgeous",
            "stunning",

        }

        cleaned = []

        seen = set()

        for keyword in keywords:

            keyword = keyword.strip()

            if not keyword:

                continue

            lower = self._normalize_keyword(
                keyword
            )
            if lower in weak_words:

                continue

            if lower in seen:

                continue

            seen.add(
                lower
            )

            cleaned.append(
                keyword.strip()
            )

        return cleaned[:49]
    
    def _rank_keywords(
        self,
        metadata: Metadata,
    ) -> list[str]:

        keywords = self._optimize_keywords(
            metadata.keywords
        )

        priority = []

        remaining = []

        normalized = {
            self._normalize_keyword(k): k
            for k in keywords
        }

        def add(value):

            if not value:
                return

            value = self._normalize_keyword(
                value
            )

            if value in normalized:

                priority.append(
                    normalized.pop(value)
                )

        add(metadata.subject)
        add(metadata.location)
        add(metadata.area)
        add(metadata.view)
        add(metadata.movement)
        add(metadata.camera_type)

        remaining.extend(
            normalized.values()
        )

        return priority + remaining

    
    def _normalize_keyword(
        self,
        keyword: str,
    ) -> str:

        keyword = keyword.lower().strip()

        keyword = re.sub(
            r"\s+",
            " ",
            keyword,
        )

        keyword = keyword.replace(
            "-",
            " ",
        )

        keyword = re.sub(
            r"\s+",
            " ",
            keyword,
        )

        return keyword

    def _penalty(
        self,
        report: QualityReport,
        points: int,
        message: str,
    ):

        report.score -= points

        report.warnings.append(
            message
        )

        if report.score < 0:

            report.score = 0


    def _check_title(
        self,
        metadata: Metadata,
        report: QualityReport,
    ):

        title = metadata.title.strip()

        if not title:

            report.title_ok = False

            self._penalty(
                report,
                30,
                "Title is empty.",
            )

            return

        if len(title) > 200:

            report.title_ok = False

            self._penalty(
                report,
                10,
                "Title is longer than Adobe Stock recommends.",
            )


    def _check_description(
        self,
        metadata: Metadata,
        report: QualityReport,
    ):

        description = metadata.description.strip()

        if not description:

            report.description_ok = False

            self._penalty(
                report,
                20,
                "Description is empty.",
            )


    def _check_keywords(
        self,
        metadata: Metadata,
        report: QualityReport,
    ):

        keywords = metadata.keywords

        if len(keywords) < 35:

            report.keywords_ok = False

            self._penalty(
                report,
                20,
                "Too few keywords.",
            )

        if len(keywords) > 49:

            report.keywords_ok = False

            self._penalty(
                report,
                10,
                "Too many keywords.",
            )

        lowered = [
            self._normalize_keyword(k)
            for k in keywords
        ]

        if len(lowered) != len(set(lowered)):

            report.keywords_ok = False

            self._penalty(
                report,
                10,
                "Duplicate keywords detected.",
            )

        weak_words = {

            "beautiful",
            "amazing",
            "nice",
            "awesome",
            "great",
            "gorgeous",
            "stunning",

        }

        for keyword in lowered:

            if keyword in weak_words:

                report.keywords_ok = False

                self._penalty(
                    report,
                    1,
                    f"Weak keyword: {keyword}",
                )

        report.score = max(
            0,
            report.score,
        )