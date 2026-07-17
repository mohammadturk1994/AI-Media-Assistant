from __future__ import annotations


CAMERA_MODEL_MAP = {
    "ILCE-7M4": "Sony A7 IV",
    "ILCE-7RM5": "Sony A7R V",
    "ILCE-7RM4": "Sony A7R IV",
    "ILCE-7M3": "Sony A7 III",
    "ILCE-7C": "Sony A7C",
    "ILCE-7CR": "Sony A7CR",
    "ILCE-7SM3": "Sony A7S III",

    "EOS R5": "Canon EOS R5",
    "EOS R6": "Canon EOS R6",
    "EOS R6m2": "Canon EOS R6 Mark II",

    "NIKON Z8": "Nikon Z8",
    "NIKON Z9": "Nikon Z9",
}


LENS_MODEL_MAP = {
    "17-28mm F2.8": "Tamron 17-28mm F2.8 Di III RXD",
    "28-75mm F2.8": "Tamron 28-75mm F2.8 Di III RXD",
    "70-180mm F2.8": "Tamron 70-180mm F2.8 Di III VXD",
}


def _clean(value: str) -> str:

    if not value:
        return ""

    return " ".join(str(value).strip().split())


def normalize_camera_make(value: str) -> str:

    return _clean(value)


def normalize_camera_model(value: str) -> str:

    value = _clean(value)

    return CAMERA_MODEL_MAP.get(value, value)


def normalize_lens(value: str) -> str:

    value = _clean(value)

    return LENS_MODEL_MAP.get(value, value)