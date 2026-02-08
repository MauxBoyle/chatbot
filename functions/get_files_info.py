
import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        # If the common path isn't the working path, give an error
        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # If directory isn't a directory, give an error
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        lines = []
        for entry_name in os.listdir(target_dir):
            entry_path = os.path.join(target_dir, entry_name)
            is_dir = os.path.isdir(entry_path)
            size = os.path.getsize(entry_path)
            line = f'- {entry_name}: file_size={size} bytes, is_dir={is_dir}'
            lines.append(line)

        result = "\n".join(lines)
        return result
    except Exception as e:
        return f"Error: {e}"
    