import subprocess
import functions.utils as utils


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
                f"STDOUT:\n{python_process.stdout}"
                if python_process.stdout
                else "No output produced"
            )
        else:
            return f"STDERR: {python_process.stderr}"

    except Exception as e:
        print(f"Error: executing Python file: {e}")
