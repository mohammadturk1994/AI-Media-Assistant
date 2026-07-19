from pathlib import Path
import json
import subprocess

from models import Metadata


PROJECT_ROOT = Path(__file__).resolve().parent

EXIFTOOL = (
    PROJECT_ROOT
    / "Tools"
    / "exiftool"
    / "exiftool.exe"
)

EXIFTOOL_TIMEOUT = 30



class MetadataIOError(Exception):
    pass



def is_exiftool_available() -> bool:
    return EXIFTOOL.is_file()



def _run_exiftool(
    arguments: list[str],
):

    if not is_exiftool_available():

        raise MetadataIOError(
            f"ExifTool not found:\n{EXIFTOOL}"
        )


    try:

        result = subprocess.run(
            [str(EXIFTOOL)] + arguments,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=EXIFTOOL_TIMEOUT,
        )

    except (
        subprocess.SubprocessError,
        OSError,
    ) as exc:

        raise MetadataIOError(
            f"ExifTool execution failed: {exc}"
        ) from exc



    if result.returncode != 0:

        raise MetadataIOError(
            result.stderr.strip()
            or result.stdout.strip()
        )


    return result



def get_exiftool_version() -> str:
    return _run_exiftool(
        ["-ver"]
    ).stdout.strip()



def _normalized_keywords(
    keywords,
):

    return sorted(
        {
            str(k).strip()
            for k in keywords
            if str(k).strip()
        }
    )



def embed_metadata(
    image_path: Path,
    metadata: Metadata,
) -> None:

    image_path = Path(
        image_path
    )

    suffix = image_path.suffix.lower()

    is_video = suffix in {
        ".mp4",
        ".mov",
        ".m4v",
        ".avi",
        ".mkv",
    }

    command = [

        "-overwrite_original",

        # Title
        f"-XMP-dc:Title={metadata.title}",
        f"-IPTC:ObjectName={metadata.title}",

        # Description
        f"-XMP-dc:Description={metadata.description}",
        f"-IPTC:Caption-Abstract={metadata.description}",

        # Location
        f"-XMP-iptcCore:Location={metadata.location}",
        f"-IPTC:City={metadata.location}",

        # Area
        f"-XMP-iptcCore:LocationCreatedCity={metadata.area}",

    ]

    if is_video:

        command.extend([

            f"-QuickTime:Title={metadata.title}",
            f"-QuickTime:Description={metadata.description}",

        ])

    else:

        command.extend([

            f"-XMP-dc:Creator={metadata.camera_type}",
            f"-XMP-photoshop:Headline={metadata.movement}",

        ])

    command.extend([

        "-XMP-dc:Subject=",
        "-IPTC:Keywords=",
        "-XMP-lr:HierarchicalSubject=",

    ])

    keywords = _normalized_keywords(
        metadata.keywords
    )

    for keyword in keywords:

        command.append(
            f"-XMP-dc:Subject+={keyword}"
        )

        command.append(
            f"-IPTC:Keywords+={keyword}"
        )

        command.append(
            f"-XMP-lr:HierarchicalSubject+={keyword}"
        )

    command.append(
        str(image_path)
    )

    _run_exiftool(
        command
    )

def read_metadata(
    image_path: Path,
) -> Metadata:

    image_path = Path(
        image_path
    )


    result = _run_exiftool(
        [
            "-a",
            "-G1",
            "-s",
            str(image_path),
        ]
    )

    result = _run_exiftool(
        [
            "-j",
            "-G",
            str(image_path),
        ]
    )

    data = json.loads(result.stdout)[0]



    title = (

        data.get("QuickTime:Title")
        or data.get("XMP:Title")
        or data.get("XMP-dc:Title")
        or data.get("Title")
        or data.get("ObjectName")
        or ""

    )



    description = (

        data.get("QuickTime:Description")
        or data.get("XMP:Description")
        or data.get("XMP-dc:Description")
        or data.get("Description")
        or data.get("Caption-Abstract")
        or ""

    )



    location = (

        data.get("Location")
        or data.get("XMP-iptcCore:Location")
        or data.get("City")
        or ""

    )



    area = (

        data.get(
            "LocationCreatedCity"
        )
        or data.get(
            "XMP-iptcCore:LocationCreatedCity"
        )
        or ""

    )



    keywords = (
        data.get("XMP-dc:Subject")
        or data.get("Subject")
        or data.get("XMP-lr:HierarchicalSubject")
        or data.get("HierarchicalSubject")
        or data.get("Keywords")
        or data.get("IPTC:Keywords")
        or []
    )


    if isinstance(
        keywords,
        str,
    ):

        keywords = [
            keywords
        ]



    return Metadata(

        filename=image_path.stem,

        location=location,

        area=area,

        title=title,

        description=description,

        keywords=_normalized_keywords(
            keywords
        ),

        editorial=False,

        editorial_reason="",

    )



def _verify_metadata(
    image_path: Path,
    expected: Metadata,
) -> tuple[bool, list[str]]:

    actual = read_metadata(
        image_path
    )


    errors = []



    if (
        actual.title.strip()
        !=
        expected.title.strip()
    ):

        errors.append(
            "Title mismatch"
        )



    if (
        expected.description.strip()
        not in
        actual.description.strip()
    ):

        errors.append(
            "Description mismatch"
        )



    if (
        expected.location.strip()
        and
        actual.location.strip()
        !=
        expected.location.strip()
    ):

        errors.append(
            "Location mismatch"
        )



    expected_keywords = {
        k.strip().lower()
        for k in expected.keywords
    }

    actual_keywords = {
        k.strip().lower()
        for k in actual.keywords
    }

    video_extensions = {
        ".mp4",
        ".mov",
        ".m4v",
        ".avi",
        ".mkv",
    }

    if Path(image_path).suffix.lower() in video_extensions:

        # Windows/QuickTime metadata is inconsistent.
        # Skip keyword verification for videos.
        pass

    else:

        if expected_keywords != actual_keywords:

            missing = expected_keywords - actual_keywords
            extra = actual_keywords - expected_keywords

            if missing:
                errors.append(
                    f"Missing keywords: {sorted(missing)}"
                )

            if extra:
                errors.append(
                    f"Unexpected keywords: {sorted(extra)}"
                )


    return (
        not errors,
        errors,
    )



def write_metadata(
    image_path: Path,
    metadata: Metadata,
    verify: bool = True,
) -> None:

    image_path = Path(
        image_path
    )


    embed_metadata(
        image_path,
        metadata,
    )


    if verify:

        success, errors = _verify_metadata(
            image_path,
            metadata,
        )


        if not success:

            raise MetadataIOError(
                "\n".join(errors)
            )