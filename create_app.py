import os
import sys

# Define the base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIRS = ['repositories', 'routers', 'schemas']


def create_myapp_dirs(app_name):
    for app_dir in APP_DIRS:
        # Define the directory and file path
        dir_path = os.path.join(BASE_DIR, 'app', app_dir, app_name)
        file_path = os.path.join(dir_path, f'{app_name}.py')

        # Create the directory if it doesn't exist
        os.makedirs(dir_path, exist_ok=True)

        # Create the file inside the directory
        with open(file_path, 'w') as f:
            f.write(f'# {app_name} module in {app_dir}\n')

    print(f"Directories and files for '{app_name}' created successfully.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: create_app.py <myapp_name>")
        sys.exit(1)

    app_name = sys.argv[1]
    create_myapp_dirs(app_name)
