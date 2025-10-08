import os
import subprocess
import sys

from google.genai import types

from config import TIMEOUT


def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    working_path = os.path.abspath(working_directory)
    filepath = os.path.abspath(os.path.join(working_directory, file_path))

    args = [] if args is None else args

    if os.path.commonpath([working_path, filepath]) != working_path:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(filepath):
        return f'Error: File "{file_path}" not found.'

    if not filepath.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    process = subprocess.Popen(
        [sys.executable, filepath, *args],
        stdout = subprocess.PIPE,
        stderr = subprocess.PIPE,
        cwd = working_path,
        text = True
    )

    try:
        stdout, stderr = process.communicate(timeout=TIMEOUT)

        if not stdout and not stderr:
            return "No output produced."

        if stderr:
            return f"STDERR: {stderr}\nProcess exited with code {process.returncode}"

        return f"STDOUT: {stdout}"

    except subprocess.TimeoutExpired:
        process.kill()
        return f"Error: Execution timed out after {TIMEOUT} seconds."

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=(
        "Execute a Python script within the working directory, "
        "optionally passing arguments to it. Captures STDOUT and STDERR."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Relative path of the Python script within the working directory. "
                    "Must exist and have a `.py` extension."
                ),
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description=(
                    "Optional list of arguments to pass to the script. "
                    "If not provided, no arguments will be used."
                ),
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Single argument string passed to the Python script.",
                ),
            ),
        },
        required=["file_path"],
    ),
)
