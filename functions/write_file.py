import functions.utils as utils


def write_file(working_directory, file_path, content):
    try:
        resolved_file_path = utils.resolve_file_write(
            working_directory,
            file_path,
        )

        with open(resolved_file_path, "w") as file:
            file.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error: {e}"
