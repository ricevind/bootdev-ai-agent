from pathlib import Path
import os


def resolve_python_file(working_directory: str, file: str):
    working_directory_path = Path(working_directory).resolve()
    file_path = Path(file)
    resolved_file_path = working_directory_path.joinpath(file_path).resolve()

    if not resolved_file_path.is_relative_to(working_directory_path):
        raise Exception(
            f'Cannot execute "{file_path}" as it is outside the permitted working directory'
        )

    if not resolved_file_path.is_file():
        raise Exception(f'File "{file_path}" not found.')

    if not resolved_file_path.suffix == ".py":
        raise Exception(f'{file_path}" is not a Python file.')

    return resolved_file_path


def resolve_file_write(working_directory: str, file: str):
    working_directory_path = Path(working_directory).resolve()
    file_path = Path(file)
    resolved_file_path = working_directory_path.joinpath(file_path).resolve()

    if not resolved_file_path.is_relative_to(working_directory_path):
        raise Exception(
            f'Cannot write to "{file_path}" as it is outside the permitted working directory'
        )

    if not resolved_file_path.is_file():
        resolved_file_directory_path = resolved_file_path.parent
        if not resolved_file_directory_path.exists():
            os.makedirs(resolved_file_directory_path)

    return resolved_file_path


def resolve_file_read(working_directory: str, file: str):
    working_directory_path = Path(working_directory).resolve()
    file_path = Path(file)
    resolved_file_path = working_directory_path.joinpath(file_path).resolve()

    if not resolved_file_path.is_relative_to(working_directory_path):
        raise Exception(
            f'Cannot read "{file_path}" as it is outside the permitted working directory'
        )

    if not resolved_file_path.is_file():
        raise Exception(f'File not found or is not a regular file: "{file_path}"')

    return resolved_file_path


def resolve_directory(working_directory: str, directory: str):
    working_directory_path = Path(working_directory).resolve()
    directory_path = Path(directory)
    resolved_directory_path = working_directory_path.joinpath(directory_path).resolve()

    if not resolved_directory_path.is_relative_to(working_directory_path):
        raise Exception(
            f'Cannot list "{directory}" as it is outside the permitted working directory'
        )

    if not resolved_directory_path.is_dir():
        raise Exception(f'"{directory}" is not a directory')

    return resolved_directory_path
