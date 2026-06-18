from typing import Dict


def write_file(
    files: Dict[str, str],
    filename: str,
    content: str
) -> Dict[str, str]:

    files[filename] = content

    return files