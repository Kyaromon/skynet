import os

def get_files_info(working_directory, directory="."):
    try:
        
        full_path = os.path.join(working_directory, directory)
        
        
        full_path = os.path.abspath(full_path)
        working_directory = os.path.abspath(working_directory)
        
        
        if not os.path.commonpath([working_directory]) == os.path.commonpath([working_directory, full_path]):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        
        if not full_path.startswith(working_directory + os.sep):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'
        
        
        result_lines = []
        for item in os.listdir(full_path):
            item_path = os.path.join(full_path, item)
            file_size = os.path.getsize(item_path) if os.path.isfile(item_path) else 0
            is_dir = os.path.isdir(item_path)
            result_lines.append(f"- {item}: file_size={file_size} bytes, is_dir={is_dir}")
        
        return "\n".join(result_lines)
        
    except (PermissionError, OSError, FileNotFoundError) as e:
        return f"Error: {str(e)}"
