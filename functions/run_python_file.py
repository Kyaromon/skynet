import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):

    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not abs_file_path.startswith(abs_working_dir + os.sep):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'


    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'


    if not file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'


    try:
        completed_process = subprocess.run(
            ['python', file_path] + args,
            cwd=working_directory,
            capture_output=True,
            text=True,
            timeout=30
        )

        stdout_output = completed_process.stdout.strip()
        stderr_output = completed_process.stderr.strip()
        return_code = completed_process.returncode

        output_lines = []
        if stdout_output:
            output_lines.append(f"STDOUT: {stdout_output}")
        if stderr_output:
            output_lines.append(f"STDERR: {stderr_output}")
        if return_code != 0:
            output_lines.append(f"Process exited with code {return_code}")

        return "\n".join(output_lines) if output_lines else "No output produced."

    except subprocess.TimeoutExpired:
        return "STDOUT: \nSTDERR: Command timed out after 30 seconds\nProcess exited with code -1"
    except Exception as e:
        return f"Error: executing Python file: {e}"
