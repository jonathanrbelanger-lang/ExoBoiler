# ============================================================================
#
#   Cell 0: Project Bedrock & Environment Hardening
#
# This is the definitive setup cell for the entire project. It performs four
# critical, idempotent operations:
#   1. Installs ALL required dependencies for the full project lifecycle.
#   2. Performs rigorous validation of the environment (Python, PyTorch, GPU).
#   3. Scaffolds a complete and organized project directory structure.
#   4. Saves an absolute path map to `project_config.json` for downstream use.
#
# ============================================================================

# ----------------------------------------------------------------------------
# 1. CORE IMPORTS FOR SETUP
# ----------------------------------------------------------------------------
import os
import sys
import subprocess
import json
import platform
import importlib
from pathlib import Path

# ----------------------------------------------------------------------------
# 2. FORWARD-THINKING DEPENDENCY MANAGEMENT
# ----------------------------------------------------------------------------
def install_dependencies():
    """
    Installs all packages required for the entire AutoTrinHTLCompr project,
    including scientific computing, auto-compilation, and parallelism.
    """
    print("--- [1/4] Installing Project Dependencies ---")
    # A comprehensive list synthesized from all project documents
    packages = {
        "Core Scientific": ["numpy", "scipy", "pandas"],
        "ML & Compute": ["torch", "torchvision"],
        "Auto-Compiler": ["PyYAML", "Jinja2", "pydantic"],
        "Build System": ["build", "setuptools", "wheel"],
        "Parallelism": ["joblib"],
        "Visualization": ["matplotlib"]
    }

    all_packages = [pkg for category in packages.values() for pkg in category]

    try:
        # Use a single, quiet pip install command for efficiency
        print(f"Installing/verifying {len(all_packages)} packages...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", *all_packages],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print("✅ All dependencies are installed and up-to-date.")

    except subprocess.CalledProcessError as e:
        print(f"❌ FATAL: Failed to install one or more dependencies.", file=sys.stderr)
        print(f"   Please check your network connection and pip configuration.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ FATAL: An unexpected error occurred during installation: {e}", file=sys.stderr)
        sys.exit(1)

# ----------------------------------------------------------------------------
# 3. ENVIRONMENT VALIDATION
# ----------------------------------------------------------------------------
def validate_environment():
    """
    Performs critical checks on the execution environment to ensure
    compatibility and availability of required hardware/software.
    """
    print("\n--- [2/4] Validating Execution Environment ---")
    checks = {}

    # Python Version Check
    py_ver_str = platform.python_version()
    py_ver_tuple = tuple(map(int, platform.python_version_tuple()[:2]))
    checks[f"Python Version >= 3.8 (Required): {py_ver_str}"] = {
        'status': py_ver_tuple >= (3, 8), 'is_critical': True
    }

    # PyTorch and GPU Check
    try:
        import torch
        checks["PyTorch Installed"] = {'status': True, 'is_critical': True}
        gpu_ok = torch.cuda.is_available()
        checks["GPU (CUDA) Available"] = {'status': gpu_ok, 'is_critical': True}
        if gpu_ok:
            gpu_name = torch.cuda.get_device_name(0)
            checks[f"GPU Type: {gpu_name}"] = {'status': True, 'is_critical': False}
            checks[f"PyTorch Version: {torch.__version__}"] = {'status': True, 'is_critical': False}
            checks[f"CUDA Version: {torch.version.cuda}"] = {'status': True, 'is_critical': False}
        else:
            checks["Note"] = {'status': "Running on CPU. Performance will be limited.", 'is_critical': False}

    except ImportError:
        checks["PyTorch Installed"] = {'status': False, 'is_critical': True}
        checks["GPU (CUDA) Available"] = {'status': False, 'is_critical': True}

    # Report Results
    all_critical_ok = True
    print("Environment Check Results:")
    for check, data in checks.items():
        status_val = data['status']
        is_critical = data.get('is_critical', False)

        if isinstance(status_val, bool):
            if status_val:
                status_str = "✅ OK"
            elif is_critical:
                status_str = "❌ FAIL"
                all_critical_ok = False
            else:
                status_str = "⚠️ WARN"
        else: # For informational notes
            status_str = f"ℹ️  {status_val}"

        print(f"  - {check}: {status_str}")

    if not all_critical_ok:
        print("\n❌ One or more CRITICAL environment checks failed. Halting execution.", file=sys.stderr)
        sys.exit(1)
    else:
        print("\n✅ All critical environment checks passed.")

# ----------------------------------------------------------------------------
# 4. DYNAMIC PROJECT SCAFFOLDING
# ----------------------------------------------------------------------------
class Project:
    """
    A class to manage the project's directory structure and configuration artifact.
    """
    def __init__(self, root_dir_name: str = "auto_trinhtl_compr"):
        self.root_dir = Path(root_dir_name).resolve()

        # Define the full, organized project structure
        self.paths = {
            "root": self.root_dir,
            "config": self.root_dir / "config",
            "templates": self.root_dir / "templates",
            "src": self.root_dir / "src",
            "outputs": self.root_dir / "outputs",
            "compiled_models": self.root_dir / "outputs" / "compiled_models",
            "results": self.root_dir / "outputs" / "results",
            "plots": self.root_dir / "outputs" / "plots",
            "config_file": self.root_dir / "project_config.json"
        }

    def scaffold(self):
        """Creates all necessary directories for the project."""
        print("\n--- [3/4] Scaffolding Project Directories ---")
        for name, path in self.paths.items():
            if name != "config_file": # All other paths are directories
                path.mkdir(parents=True, exist_ok=True)
                print(f"  - Ensured directory exists: {path}")

        # Create __init__.py to make compiled_models an importable package
        init_py_path = self.paths["compiled_models"] / "__init__.py"
        init_py_path.touch(exist_ok=True)
        print(f"  - Ensured package file exists: {init_py_path}")
        print("✅ Project structure is ready.")

    def save_config_artifact(self):
        """
        Saves the absolute paths to a JSON file for use by other cells.
        This makes the project portable and resilient to path changes.
        """
        print("\n--- [4/4] Saving Configuration Artifact ---")

        # Convert all Path objects to absolute strings for the JSON file
        config_data = {
            "project_name": "AutoTrinHTLCompr",
            "paths": {name: str(path) for name, path in self.paths.items()}
        }

        config_path = self.paths["config_file"]
        try:
            with open(config_path, 'w') as f:
                json.dump(config_data, f, indent=4)
            print(f"✅ Project configuration artifact saved to: {config_path}")
        except Exception as e:
            print(f"❌ FATAL: Could not write config file to {config_path}: {e}", file=sys.stderr)
            sys.exit(1)

# ----------------------------------------------------------------------------
# 5. MAIN EXECUTION BLOCK
# ----------------------------------------------------------------------------
if __name__ == '__main__':
    # Clear output for a clean run
    try:
        from IPython.display import clear_output
        clear_output()
    except ImportError:
        pass # Not in an IPython environment

    print("="*80)
    print("🚀 INITIALIZING PROJECT: AutoTrinHTLCompr - OPERATION BEDROCK")
    print("="*80)

    # Execute the setup pipeline
    install_dependencies()
    validate_environment()

    project = Project()
    project.scaffold()
    project.save_config_artifact()

    # Final summary for the user
    print("\n" + "="*80)
    print("✅ SETUP COMPLETE. THE PROJECT IS READY.")
    print("The environment is configured and the project structure is created.")
    print("\nIn subsequent cells, load the configuration artifact to get all paths:")
    print("--------------------------------------------------------------------")
    print("import json; from pathlib import Path;")
    print("with open('auto_trinhtl_compr/project_config.json', 'r') as f:")
    print("    config = json.load(f)")
    print("    paths = {name: Path(path) for name, path in config['paths'].items()}")
    print("--------------------------------------------------------------------")
    print("="*80)
