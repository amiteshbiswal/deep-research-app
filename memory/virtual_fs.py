from typing import Dict


class VirtualFileSystem:

    def __init__(self):
        self.files: Dict[str, str] = {}

    def write_file(
        self,
        filename: str,
        content: str
    ):
        self.files[filename] = content

    def read_file(
        self,
        filename: str
    ) -> str:

        return self.files.get(
            filename,
            ""
        )

    def list_files(self):
        return list(
            self.files.keys()
        )