import os

from google.genai import types

from config import MAX_CHARS

def get_file_content(working_directory: str, file_path: str) -> str:
    working_path = os.path.abspath(working_directory)
    file_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not file_path.startswith(working_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(file_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if not len(file_content_string) < MAX_CHARS:
                file_content_string += f'\n[...File "{file_path}" truncated at 10000 characters]'
        
        return file_content_string
    
    except Exception as e:
        return f"Error reading the file: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=(
        "Read and return the content of a text file, limited to MAX_CHARS, "
        "ensuring access stays within the working directory."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Path to the file, relative to the working directory. "
                    "Must be inside the working directory."
                ),
            ),
        },
        required=["file_path"],
    ),
)
