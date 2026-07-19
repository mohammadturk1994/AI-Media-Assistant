from pathlib import Path
import re
import shutil

from models import Metadata


IMAGE_EXTENSIONS = {

    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".webp",
    ".tif",
    ".tiff",

}

RAW_EXTENSIONS = {

    ".dng",
    ".arw",
    ".cr2",
    ".cr3",
    ".nef",
    ".nrw",
    ".orf",
    ".raf",
    ".rw2",
    ".pef",
    ".srw",

}

VIDEO_EXTENSIONS = {

    ".mp4",
    ".mov",
    ".m4v",
    ".avi",
    ".mkv",

}

SUPPORTED_EXTENSIONS = (
    IMAGE_EXTENSIONS
    |
    RAW_EXTENSIONS
    |
    VIDEO_EXTENSIONS
)


INVALID_CHARS = r'[<>:"/\\|?*\x00-\x1F]'



def get_media_files(
    folder: Path,
) -> list[Path]:

    return sorted(
        file
        for file in Path(folder).rglob("*")
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def _clean_words(
    value: str,
) -> str:

    if not value:
        return ""


    value = str(value).lower()


    value = re.sub(
        INVALID_CHARS,
        "",
        value,
    )


    value = value.replace(
        "&",
        " and ",
    )


    value = re.sub(
        r"[^\w\s-]",
        "",
        value,
    )


    value = value.replace(
        "-",
        " ",
    )


    words = value.split()

    cleaned = []
    seen = set()

    for word in words:

        if word in seen:
            continue

        seen.add(word)
        cleaned.append(word)


    return "_".join(cleaned)



def _remove_duplicate_parts(
    parts: list[str],
) -> list[str]:

    result = []

    existing = set()


    for part in parts:

        words = part.split("_")

        filtered = []

        for word in words:

            if word not in existing:

                existing.add(word)

                filtered.append(word)


        if filtered:

            result.append(
                "_".join(filtered)
            )


    return result



def generate_filename(
    metadata: Metadata,
    original_path: Path,
) -> str:


    is_video = (
        original_path.suffix.lower()
        in VIDEO_EXTENSIONS
    )


    parts = []


    if is_video:

        raw_parts = [

            metadata.area,

            metadata.camera_type,

            metadata.movement,

            metadata.subject,

        ]


    else:

        raw_parts = [

            metadata.area,

            metadata.subject,

            metadata.view,

        ]



    for item in raw_parts:

        cleaned = _clean_words(
            item
        )

        if cleaned:

            parts.append(
                cleaned
            )


    parts = _remove_duplicate_parts(
        parts
    )


    if not parts:

        return "untitled"


    return "_".join(parts)



def build_filename(
    metadata: Metadata,
    original_suffix: str,
    original_path: Path,
) -> str:


    filename = generate_filename(
        metadata,
        original_path,
    )


    metadata.filename = filename


    suffix = original_suffix.lower()


    if not suffix.startswith("."):

        suffix = "." + suffix


    return filename + suffix



def unique_path(
    path: Path,
) -> Path:

    path = Path(path)

    if not path.exists():
        return path


    counter = 1


    while True:

        candidate = path.with_name(
            f"{path.stem}_{counter}{path.suffix}"
        )


        if not candidate.exists():

            return candidate


        counter += 1



def rename_file(
    original_path: Path,
    metadata: Metadata,
) -> Path:

    new_name = build_filename(
        metadata,
        original_path.suffix,
        original_path,
    )

    destination = unique_path(
        original_path.with_name(new_name)
    )

    if original_path.resolve() == destination.resolve():
        return original_path

    shutil.move(
        str(original_path),
        str(destination),
    )

    return destination