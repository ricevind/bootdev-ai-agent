import functions.utils as utils
import functions.config as config
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads file content from provided path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to file which contents will be read, relative to the working directory.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path) -> str:
    try:
        resolved_file_path = utils.resolve_file_read(working_directory, file_path)

        with open(resolved_file_path, "r") as file:
            content = file.read(config.FILE_CONTENT_LIMIT)

            if len(content) >= config.FILE_CONTENT_LIMIT:
                content += f'[...File "{file_path}" truncated at 10000 characters]'

            return content
    except Exception as E:
        return f"Error: {E}"
