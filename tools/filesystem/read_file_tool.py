from typing import Dict


def read_file(
    files: Dict[str, str],
    filename: str
) -> str:

    return files.get(
        filename,
        ""
    )