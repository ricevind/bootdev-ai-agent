import subprocess
import functions.utils as utils
from google.genai import types


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file located in the specified directory with optional arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional arguments to pass to the Python file.",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    try:
        resolved_file_path = utils.resolve_python_file(working_directory, file_path)

        python_process = subprocess.run(
            ["python", resolved_file_path, *args],
            timeout=30,
            text=True,
            capture_output=True,
            check=True,
        )

        if python_process.returncode == 0:
            return (
                f"STDOUT:\n{python_process.stdout or python_process.stderr}"
                if python_process.stdout or python_process.stderr
                else "No output produced"
            )
        else:
            return f"STDERR: {python_process.stderr}"

    except Exception as e:
        return f"Error: {e}"
