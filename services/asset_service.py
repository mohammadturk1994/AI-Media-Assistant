from pathlib import Path

from media import rename_file
from metadata_io import write_metadata


class AssetServiceError(Exception):
    pass


class AssetService:

    @staticmethod
    def apply_metadata(
        image_path: Path,
        metadata,
        rename: bool = True,
        write: bool = True,
        verify: bool = True,
    ) -> Path:
        """
        Apply metadata safely.

        Order:
            1. Rename file (optional)
            2. Write metadata (optional)

        If metadata writing fails after a rename,
        the original filename is restored.
        """

        original_path = image_path
        current_path = image_path
        renamed = False

        try:

            if rename:

                new_path = rename_file(
                    current_path,
                    metadata,
                )

                renamed = (
                    new_path != current_path
                )

                current_path = new_path

            if write:

                write_metadata(
                    current_path,
                    metadata,
                    verify=verify,
                )

            return current_path

        except Exception as exc:

            if renamed and current_path.exists():

                try:

                    current_path.rename(
                        original_path
                    )

                except Exception:
                    pass

            raise AssetServiceError(
                str(exc)
            ) from exc

    @staticmethod
    def apply_changes(
        result,
        *,
        rename: bool = False,
        write: bool = False,
        verify: bool = True,
    ):

        final_path = AssetService.apply_metadata(
            image_path=result.final_path,
            metadata=result.metadata,
            rename=rename,
            write=write,
            verify=verify,
        )

        result.final_path = final_path

        return result