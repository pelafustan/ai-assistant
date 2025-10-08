import os

from google.genai import types

def write_file(working_directory: str, file_path: str, content: str) -> str | None:
    working_path = os.path.abspath(working_directory)
    filepath = os.path.abspath(os.path.join(working_path, file_path))

    if not filepath.startswith(working_path):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    try:
        directory = os.path.dirname(filepath)

        if not os.path.exists(directory):
            os.makedirs(directory)

        with open(filepath, "w") as file:
            file.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: cannot write\n  {e}"

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description=(
        "Write content into a file located within the working directory. "
        "If the file exists, its content will be overwritten."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Relative path of the file to write to, inside the working directory. "
                    "Parent directories must exist."
                ),
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description=(
                    "The text content to be written into the file. "
                    "Overwrites existing content if the file already exists."
                ),
            ),
        },
        required=["file_path", "content"],
    ),
)
