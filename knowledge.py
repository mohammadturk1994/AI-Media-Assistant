import json
import re
from pathlib import Path


class KnowledgeEngine:

    def __init__(self):

        with open(
            Path("Knowledge/stock_rules.json"),
            "r",
            encoding="utf-8"
        ) as f:
            self.rules = json.load(f)

    def get_rules(self):
        return self.rules

    def location(self, text):

        if not text:
            return None

        text = re.sub(r"\(.*?\)", "", text.lower())

        for key, value in self.rules["locations"].items():

            if key in text:
                return value

        return None

    def clean_subject(self, subject):

        if not subject:
            return ""

        subject = subject.strip()

        cleanup = sorted(
            self.rules["subject_cleanup"].items(),
            key=lambda x: len(x[0]),
            reverse=True
        )

        lower = subject.lower()

        for key, value in cleanup:

            if key in lower:
                return value

        return subject


knowledge = KnowledgeEngine()

