Project Bedrock: A Resilient Python Setup Boilerplate
This Python script (exoboiler.py) is a robust, "set-it-and-forget-it" boilerplate for initializing complex Python projects, particularly in data science and machine learning.
Its primary goal is execution safety and resilience. It is designed to be run in any environment (a new VM, a container, a local machine, or a notebook) and will either succeed completely or fail safely with a clear, critical error message, preventing a partially-configured or broken state.
Core Features
This script is built as a sequential pipeline that performs four critical, idempotent operations:
 * Dependency Installation: Installs a comprehensive list of all project dependencies using pip.
 * Environment Validation: Performs rigorous checks on the environment (e.g., Python version, PyTorch, GPU availability).
 * Project Scaffolding: Creates the entire project directory structure.
 * Configuration Artifact: Saves a project_config.json file containing absolute paths to all created directories, ensuring portability for all downstream scripts and notebooks.
🛡️ Resilience and Failsafes
The script's design prioritizes stability and safe failure over "best-effort" execution.
 * Critical Failure & Halt: The script uses sys.exit(1) to immediately halt execution if any critical step fails. This includes:
   * Failure to install pip packages.
   * Failure of a critical environment check (like a wrong Python version or missing PyTorch).
   * Failure to write the final project_config.json artifact due to permissions or other I/O errors.
 * Idempotent by Design: Every operation is idempotent, meaning the script can be run multiple times without causing errors or changing the result after the first successful run.
   * pip install naturally handles already-installed packages.
   * path.mkdir(parents=True, exist_ok=True) ensures directories are created only if they don't exist.
   * path.touch(exist_ok=True) ensures files are created only if they don't exist.
 * Explicit Error Handling: The script avoids generic except Exception blocks where possible, instead catching specific, expected errors like subprocess.CalledProcessError (for pip failures) and ImportError (for library checks).
 * Critical vs. Non-Critical Validation: The validate_environment() function distinguishes between critical checks (which halt execution if-failed) and informational checks (like logging the specific GPU name), providing a clear and actionable report.
 * Environment-Aware: The script gracefully handles being run in different environments (e.g., a standard Python shell vs. an IPython/Jupyter notebook) by wrapping notebook-specific commands like clear_output() in a try...except block.
 * Portable Path Management: By using pathlib.Path.resolve() and saving absolute string paths to the project_config.json, it completely eliminates relative path issues (../..) for any other script that consumes the config file.
🚀 How to Use
 * Customize the Boilerplate:
   * In install_dependencies(), modify the packages dictionary to list your project's dependencies.
   * In the Project class __init__, change the root_dir_name to your project's name and update the self.paths dictionary to define your desired directory structure.
   * In validate_environment(), add, remove, or modify checks as needed for your project (e.g., check for API keys in environment variables).
 * Run the Script:
   * In a Notebook: Place the entire script in the first cell and run it.
   * In a Shell: Save the file as setup.py (or similar) and run:
     python setup.py

 * Use the Configuration Artifact:
   After the script runs successfully, a project_config.json will exist in your root directory. In any subsequent notebook or script, you can load this "single source of truth" for all paths:
   import json
from pathlib import Path

# Load the configuration artifact
with open('your_project_root/project_config.json', 'r') as f:
    config = json.load(f)

# Re-create the Path objects
paths = {name: Path(path) for name, path in config['paths'].items()}

# Now you can safely access all project paths, e.g.:
print(f"Source directory: {paths['src']}")
print(f"Results will be saved to: {paths['results']}")

