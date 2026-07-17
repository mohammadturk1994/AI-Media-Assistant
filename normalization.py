from typing import List


VIEW_MAP = {
    "drone": "drone",
    "aerial": "drone",
    "bird's eye view": "drone",
    "birds eye view": "drone",
    "top view": "drone",

    "street": "street",

    "interior": "interior",
    "inside": "interior",

    "exterior": "exterior",
    "outside": "exterior",

    "close up": "close_up",
    "close-up": "close_up",
    "macro": "close_up",

    "wide": "wide_angle",
    "wide angle": "wide_angle",
}


TIME_MAP = {
    "sunrise": "sunrise",

    "morning": "morning",

    "day": "day",
    "daytime": "day",

    "golden hour": "sunset",
    "sunset": "sunset",

    "blue hour": "blue_hour",

    "evening": "night",
    "night": "night",
    "nighttime": "night",
}


SEASON_MAP = {
    "spring": "spring",
    "summer": "summer",
    "autumn": "autumn",
    "fall": "autumn",
    "winter": "winter",
}


def _clean(value: str) -> str:

    if not value:
        return ""

    return " ".join(value.strip().lower().split())


def normalize_view(value: str) -> str:

    value = _clean(value)

    return VIEW_MAP.get(value, value)


def normalize_time(value: str) -> str:

    value = _clean(value)

    return TIME_MAP.get(value, value)


def normalize_season(value: str) -> str:

    value = _clean(value)

    return SEASON_MAP.get(value, value)


def normalize_location(value: str) -> str:

    return _clean(value)


def normalize_subject(value: str) -> str:

    return _clean(value)


def normalize_keywords(keywords: List[str]) -> List[str]:

    result = []
    seen = set()

    for keyword in keywords:

        keyword = _clean(keyword)

        if not keyword:
            continue

        if keyword not in seen:
            seen.add(keyword)
            result.append(keyword)

    return result