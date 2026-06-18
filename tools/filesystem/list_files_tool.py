from typing import Dict


def list_files(
    files: Dict[str, str]
):

    return list(
        files.keys()
    )