from typing import TypedDict
import functions.utils as utils


class FileInfo(TypedDict):
    name: str
    size: int
    is_dir: bool


def get_files_info(working_directory: str, directory=".") -> str:
    try:
        resolved_directory_path = utils.resolve_directory(working_directory, directory)
        files_info: list[FileInfo] = []

        for file in resolved_directory_path.iterdir():
            files_info.append(
                FileInfo(name=file.name, size=file.stat().st_size, is_dir=file.is_dir())
            )

        return _format_files_info(files_info)
    except Exception as E:
        return f"Error: {E}"


def _format_files_info(files_info: list[FileInfo]) -> str:
    formatted_lines = [
        f"{file_info['name']}: file_size={file_info['size']}, is_dir={file_info['is_dir']}"
        for file_info in files_info
    ]

    return "\n".join(formatted_lines)
