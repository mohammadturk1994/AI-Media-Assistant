import json
import subprocess
from pathlib import Path


EXIFTOOL_PATH = (
    Path(__file__).parent
    / "Tools"
    / "exiftool"
    / "exiftool.exe"
)



class LocationError(Exception):
    pass



def extract_gps(
    media_path: Path,
) -> dict:

    """
    Extract GPS metadata from image/video
    using ExifTool.
    """

    if not EXIFTOOL_PATH.exists():

        raise LocationError(
            "ExifTool not found."
        )


    try:

        result = subprocess.run(
            [
                str(EXIFTOOL_PATH),
                "-json",
                "-GPSLatitude",
                "-GPSLongitude",
                "-GPSAltitude",
                "-CameraModelName",
                "-Model",
                str(media_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )


        if result.returncode != 0:

            raise LocationError(
                result.stderr
            )


        data = json.loads(
            result.stdout
        )


        if not data:

            return {}


        return data[0]


    except Exception as exc:

        raise LocationError(
            str(exc)
        ) from exc



def get_location(
    media_path: Path,
) -> dict:

    """
    Return GPS information.

    Example output:

    {
        "latitude":36.54,
        "longitude":31.99,
        "altitude":120,
        "camera":"DJI Mini 3 Pro"
    }
    """


    metadata = extract_gps(
        media_path
    )


    return {

        "latitude":
            metadata.get(
                "GPSLatitude",
                "",
            ),

        "longitude":
            metadata.get(
                "GPSLongitude",
                "",
            ),

        "altitude":
            metadata.get(
                "GPSAltitude",
                "",
            ),

        "camera":
            (
                metadata.get(
                    "CameraModelName"
                )
                or metadata.get(
                    "Model"
                )
                or ""
            ),

    }