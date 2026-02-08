import os, sys, subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs Python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Additional arguments",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Single argument string",
                ),
            ), 
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        # If the common path isn't the working path, give an error
        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # If directory isn't a directory, give an error
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_dir]
        #if len(sys.argv) > 1:
        #    command.extend(*args) # 6. Use .extend() to add additional arguments
        if args:
            command.extend(args)
        cp_out = subprocess.run(command, capture_output=True, timeout=30, text=True) # 7.  output of subprocess.run()
        
        if cp_out.returncode != 0:
            code_out = f"Process exited with code {cp_out.returncode}"
        else:
            code_out = ""
        
        if cp_out.stdout is None and cp_out.stderr is None:
            error_out = "No output produced"
        else:
            error_out = f"STDOUT: {cp_out.stdout}, STDERR: {cp_out.stderr}"    
        
        out_string = f"{code_out}; {error_out}"
        return out_string

    except Exception as e:
        return f"Error: executing Python file: {e}"