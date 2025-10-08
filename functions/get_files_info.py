import os

from google.genai import types

def get_files_info(working_directory: str, directory: str ='.') -> str:
    try:
        working_path = os.path.abspath(working_directory)
        directory_path = os.path.abspath(os.path.join(working_directory, directory))

        if not directory_path.startswith(working_path):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(directory_path):
            return f'Error: "{directory}" is not a directory'

        data = ""
        for entry in os.scandir(directory_path):
            data += f"- {entry.name}: file_size={os.stat(entry).st_size} bytes, is_dir={os.path.isdir(entry)}\n"

        return data

    except Exception as e:
        return f"Error: something went wrong... \n  {e}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description=(
        "List files within a directory under the working directory, "
        "returning file names and their sizes. "
        "Access is restricted to the working directory."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Relative path of the directory to list files from. "
                    "If omitted, the working directory itself is used."
                ),
            ),
        },
    ),
)
