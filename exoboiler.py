# ============================================================================
#
#   Cell 0: Project Bedrock & Environment Hardening (Enhanced Edition)
#
# This is the definitive setup cell for the entire project. It performs:
#   1. Installs ALL required dependencies with version tracking
#   2. Performs rigorous validation of the environment (Python, PyTorch, GPU)
#   3. Scaffolds a complete and organized project directory structure
#   4. Saves configuration artifacts with absolute paths
#   5. Logs all operations and errors to timestamped JSON artifacts
#   6. Creates a setup manifest for reproducibility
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
from datetime import datetime
from typing import Dict, List, Any, Optional
import traceback


# ----------------------------------------------------------------------------
# 2. STRUCTURED LOGGING SYSTEM
# ----------------------------------------------------------------------------
class SetupLogger:
    """
    A comprehensive logging system that tracks all setup operations,
    errors, warnings, and system state to JSON artifacts.
    """
    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.timestamp = datetime.now().isoformat()
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        self.logs = {
            "session_id": self.session_id,
            "timestamp_start": self.timestamp,
            "timestamp_end": None,
            "status": "in_progress",
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "operations": [],
            "errors": [],
            "warnings": [],
            "environment": {},
            "installed_packages": {}
        }
    
    def log_operation(self, operation: str, status: str, details: Optional[Dict] = None):
        """Log a setup operation with status and optional details."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "status": status,
            "details": details or {}
        }
        self.logs["operations"].append(entry)
        
    def log_error(self, operation: str, error: Exception, fatal: bool = True):
        """Log an error with full traceback."""
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc(),
            "fatal": fatal
        }
        self.logs["errors"].append(error_entry)
        
    def log_warning(self, operation: str, message: str, details: Optional[Dict] = None):
        """Log a warning that doesn't halt execution."""
        warning_entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "message": message,
            "details": details or {}
        }
        self.logs["warnings"].append(warning_entry)
    
    def log_environment(self, env_data: Dict[str, Any]):
        """Log environment validation results."""
        self.logs["environment"] = env_data
    
    def log_package(self, package_name: str, version: str, status: str):
        """Log installed package versions."""
        self.logs["installed_packages"][package_name] = {
            "version": version,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
    
    def finalize(self, overall_status: str):
        """Finalize the log and save to disk."""
        self.logs["timestamp_end"] = datetime.now().isoformat()
        self.logs["status"] = overall_status
        
        # Save main log
        log_file = self.log_dir / f"setup_log_{self.session_id}.json"
        with open(log_file, 'w') as f:
            json.dump(self.logs, f, indent=2)
        
        # Save error log separately if errors exist
        if self.logs["errors"]:
            error_file = self.log_dir / f"setup_errors_{self.session_id}.json"
            with open(error_file, 'w') as f:
                json.dump({
                    "session_id": self.session_id,
                    "timestamp": self.timestamp,
                    "errors": self.logs["errors"]
                }, f, indent=2)
        
        return log_file


# ----------------------------------------------------------------------------
# 3. ENHANCED DEPENDENCY MANAGEMENT
# ----------------------------------------------------------------------------
def install_dependencies(logger: SetupLogger):
    """
    Installs all packages required for the project with version tracking
    and detailed logging of each installation.
    """
    print("--- [1/5] Installing Project Dependencies ---")
    
    packages = {
        "Core Scientific": ["numpy", "scipy", "pandas"],
        "ML & Compute": ["torch", "torchvision"],
        "Auto-Compiler": ["PyYAML", "Jinja2", "pydantic"],
        "Build System": ["build", "setuptools", "wheel"],
        "Parallelism": ["joblib"],
        "Visualization": ["matplotlib"],
        "Utilities": ["tqdm", "psutil"]  # Added for progress bars and system monitoring
    }

    all_packages = []
    for category, pkgs in packages.items():
        all_packages.extend(pkgs)

    try:
        logger.log_operation("dependency_installation", "started", 
                           {"total_packages": len(all_packages), 
                            "categories": list(packages.keys())})
        
        print(f"Installing/verifying {len(all_packages)} packages...")
        
        # Install packages
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", *all_packages],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE
        )
        
        # Verify and log versions
        print("Verifying installed package versions...")
        for pkg in all_packages:
            try:
                # Handle package name variations (e.g., PyYAML -> yaml)
                import_name = pkg
                if pkg == "PyYAML":
                    import_name = "yaml"
                elif pkg == "Jinja2":
                    import_name = "jinja2"
                    
                module = importlib.import_module(import_name)
                version = getattr(module, "__version__", "unknown")
                logger.log_package(pkg, version, "installed")
                print(f"  ✓ {pkg}: {version}")
            except Exception as e:
                logger.log_warning("package_verification", 
                                 f"Could not verify {pkg}", 
                                 {"error": str(e)})
        
        logger.log_operation("dependency_installation", "completed")
        print("✅ All dependencies are installed and up-to-date.")
        return True

    except subprocess.CalledProcessError as e:
        error_msg = f"Failed to install one or more dependencies"
        logger.log_error("dependency_installation", e, fatal=True)
        print(f"❌ FATAL: {error_msg}", file=sys.stderr)
        print(f"   Please check your network connection and pip configuration.", file=sys.stderr)
        return False
        
    except Exception as e:
        logger.log_error("dependency_installation", e, fatal=True)
        print(f"❌ FATAL: An unexpected error occurred during installation: {e}", file=sys.stderr)
        return False


# ----------------------------------------------------------------------------
# 4. ENHANCED ENVIRONMENT VALIDATION
# ----------------------------------------------------------------------------
def validate_environment(logger: SetupLogger):
    """
    Performs critical checks on the execution environment with detailed
    logging of all system capabilities and limitations.
    """
    print("\n--- [2/5] Validating Execution Environment ---")
    logger.log_operation("environment_validation", "started")
    
    checks = {}
    env_data = {
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "processor": platform.processor(),
        "checks": {}
    }

    # Python Version Check
    py_ver_str = platform.python_version()
    py_ver_tuple = tuple(map(int, platform.python_version_tuple()[:2]))
    py_check = py_ver_tuple >= (3, 8)
    checks[f"Python Version >= 3.8 (Required): {py_ver_str}"] = {
        'status': py_check, 'is_critical': True
    }
    env_data["checks"]["python_version"] = {"value": py_ver_str, "pass": py_check}

    # PyTorch and GPU Check
    try:
        import torch
        checks["PyTorch Installed"] = {'status': True, 'is_critical': True}
        env_data["pytorch_version"] = torch.__version__
        
        gpu_ok = torch.cuda.is_available()
        checks["GPU (CUDA) Available"] = {'status': gpu_ok, 'is_critical': True}
        env_data["cuda_available"] = gpu_ok
        
        if gpu_ok:
            gpu_name = torch.cuda.get_device_name(0)
            gpu_count = torch.cuda.device_count()
            cuda_version = torch.version.cuda
            
            checks[f"GPU Type: {gpu_name}"] = {'status': True, 'is_critical': False}
            checks[f"GPU Count: {gpu_count}"] = {'status': True, 'is_critical': False}
            checks[f"PyTorch Version: {torch.__version__}"] = {'status': True, 'is_critical': False}
            checks[f"CUDA Version: {cuda_version}"] = {'status': True, 'is_critical': False}
            
            env_data["gpu"] = {
                "name": gpu_name,
                "count": gpu_count,
                "cuda_version": cuda_version,
                "compute_capability": torch.cuda.get_device_capability(0)
            }
            
            # Memory information
            if hasattr(torch.cuda, 'get_device_properties'):
                props = torch.cuda.get_device_properties(0)
                total_memory_gb = props.total_memory / (1024**3)
                checks[f"GPU Memory: {total_memory_gb:.2f} GB"] = {'status': True, 'is_critical': False}
                env_data["gpu"]["memory_gb"] = total_memory_gb
        else:
            warning_msg = "Running on CPU. Performance will be limited."
            checks["Note"] = {'status': warning_msg, 'is_critical': False}
            logger.log_warning("environment_validation", warning_msg)
            env_data["gpu"] = None

    except ImportError as e:
        checks["PyTorch Installed"] = {'status': False, 'is_critical': True}
        checks["GPU (CUDA) Available"] = {'status': False, 'is_critical': True}
        logger.log_error("environment_validation", e, fatal=True)
        env_data["pytorch_version"] = None
        env_data["cuda_available"] = False

    # Additional system checks
    try:
        import psutil
        cpu_count = psutil.cpu_count(logical=True)
        memory_gb = psutil.virtual_memory().total / (1024**3)
        checks[f"CPU Cores: {cpu_count}"] = {'status': True, 'is_critical': False}
        checks[f"System Memory: {memory_gb:.2f} GB"] = {'status': True, 'is_critical': False}
        env_data["system"] = {
            "cpu_cores": cpu_count,
            "memory_gb": memory_gb,
            "disk_usage": {
                "total_gb": psutil.disk_usage('/').total / (1024**3),
                "free_gb": psutil.disk_usage('/').free / (1024**3)
            }
        }
    except:
        pass  # psutil is optional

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
        else:  # For informational notes
            status_str = f"ℹ️  {status_val}"

        print(f"  - {check}: {status_str}")

    # Log environment data
    logger.log_environment(env_data)

    if not all_critical_ok:
        logger.log_operation("environment_validation", "failed", 
                           {"reason": "critical_checks_failed"})
        print("\n❌ One or more CRITICAL environment checks failed. Halting execution.", file=sys.stderr)
        return False
    else:
        logger.log_operation("environment_validation", "completed")
        print("\n✅ All critical environment checks passed.")
        return True


# ----------------------------------------------------------------------------
# 5. ENHANCED PROJECT SCAFFOLDING
# ----------------------------------------------------------------------------
class Project:
    """
    A class to manage the project's directory structure, configuration
    artifacts, and setup manifest.
    """
    def __init__(self, root_dir_name: str = "auto_trinhtl_compr", logger: Optional[SetupLogger] = None):
        self.root_dir = Path(root_dir_name).resolve()
        self.logger = logger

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
            "logs": self.root_dir / "logs",
            "checkpoints": self.root_dir / "checkpoints",  # Added for model checkpoints
            "data": self.root_dir / "data",  # Added for data storage
            "config_file": self.root_dir / "project_config.json",
            "manifest_file": self.root_dir / "setup_manifest.json"
        }

    def scaffold(self):
        """Creates all necessary directories for the project."""
        print("\n--- [3/5] Scaffolding Project Directories ---")
        if self.logger:
            self.logger.log_operation("directory_scaffolding", "started")
        
        created_dirs = []
        for name, path in self.paths.items():
            if name not in ["config_file", "manifest_file"]:  # Skip file paths
                try:
                    path.mkdir(parents=True, exist_ok=True)
                    created_dirs.append(str(path))
                    print(f"  - Ensured directory exists: {path}")
                except Exception as e:
                    if self.logger:
                        self.logger.log_error(f"directory_creation_{name}", e, fatal=False)
                    print(f"  ⚠️  Warning: Could not create {path}: {e}")

        # Create __init__.py files to make directories importable packages
        package_dirs = ["src", "compiled_models"]
        for dir_name in package_dirs:
            init_py_path = self.paths[dir_name] / "__init__.py"
            init_py_path.touch(exist_ok=True)
            print(f"  - Ensured package file exists: {init_py_path}")
        
        # Create a .gitignore file
        gitignore_path = self.root_dir / ".gitignore"
        if not gitignore_path.exists():
            gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
*.egg-info/

# Project specific
/logs/*
!/logs/.gitkeep
/checkpoints/*
!/checkpoints/.gitkeep
/outputs/results/*
/outputs/plots/*
*.log
.DS_Store
"""
            gitignore_path.write_text(gitignore_content)
            print(f"  - Created .gitignore: {gitignore_path}")
        
        if self.logger:
            self.logger.log_operation("directory_scaffolding", "completed",
                                    {"directories_created": created_dirs})
        print("✅ Project structure is ready.")
        return True

    def save_config_artifact(self):
        """
        Saves the absolute paths to a JSON file for use by other cells.
        This makes the project portable and resilient to path changes.
        """
        print("\n--- [4/5] Saving Configuration Artifacts ---")
        if self.logger:
            self.logger.log_operation("config_artifact_creation", "started")

        # Convert all Path objects to absolute strings for the JSON file
        config_data = {
            "project_name": "INSERTPROJECTNAMEHERE",
            "created_at": datetime.now().isoformat(),
            "python_version": platform.python_version(),
            "paths": {name: str(path) for name, path in self.paths.items()}
        }

        config_path = self.paths["config_file"]
        try:
            with open(config_path, 'w') as f:
                json.dump(config_data, f, indent=4)
            print(f"✅ Project configuration artifact saved to: {config_path}")
            if self.logger:
                self.logger.log_operation("config_artifact_creation", "completed",
                                        {"config_file": str(config_path)})
            return True
        except Exception as e:
            if self.logger:
                self.logger.log_error("config_artifact_creation", e, fatal=True)
            print(f"❌ FATAL: Could not write config file to {config_path}: {e}", file=sys.stderr)
            return False

    def save_manifest(self, logger: SetupLogger):
        """
        Creates a comprehensive setup manifest with all environment details,
        installed packages, and setup status for reproducibility.
        """
        print("\n--- [5/5] Creating Setup Manifest ---")
        
        manifest = {
            "project_name": "INSERTPROJECTNAMEHERE",
            "setup_timestamp": datetime.now().isoformat(),
            "session_id": logger.session_id,
            "environment": logger.logs.get("environment", {}),
            "installed_packages": logger.logs.get("installed_packages", {}),
            "paths": {name: str(path) for name, path in self.paths.items()},
            "setup_status": logger.logs.get("status", "unknown"),
            "errors_encountered": len(logger.logs.get("errors", [])),
            "warnings_encountered": len(logger.logs.get("warnings", []))
        }
        
        manifest_path = self.paths["manifest_file"]
        try:
            with open(manifest_path, 'w') as f:
                json.dump(manifest, f, indent=4)
            print(f"✅ Setup manifest saved to: {manifest_path}")
            logger.log_operation("manifest_creation", "completed",
                               {"manifest_file": str(manifest_path)})
            return True
        except Exception as e:
            logger.log_error("manifest_creation", e, fatal=False)
            print(f"⚠️  Warning: Could not write manifest file: {e}")
            return False


# ----------------------------------------------------------------------------
# 6. MAIN EXECUTION BLOCK
# ----------------------------------------------------------------------------
def main():
    """Main setup execution with comprehensive error handling and logging."""
    # Clear output for a clean run
    try:
        from IPython.display import clear_output
        clear_output()
    except ImportError:
        pass  # Not in an IPython environment

    print("="*80)
    print("🚀 INITIALIZING PROJECT: INSERTPROJECTNAMEHERE - OPERATION BEDROCK")
    print("="*80)

    # Initialize project structure first to get log directory
    project = Project()
    project.paths["logs"].mkdir(parents=True, exist_ok=True)
    
    # Initialize logger
    logger = SetupLogger(project.paths["logs"])
    logger.log_operation("setup_initialization", "started")
    
    # Track overall success
    all_success = True

    # Execute the setup pipeline
    try:
        if not install_dependencies(logger):
            all_success = False
            
        if not validate_environment(logger):
            all_success = False
            logger.finalize("failed")
            sys.exit(1)

        # Re-initialize project with logger
        project.logger = logger
        if not project.scaffold():
            all_success = False
            
        if not project.save_config_artifact():
            all_success = False
            logger.finalize("failed")
            sys.exit(1)
        
        project.save_manifest(logger)

    except Exception as e:
        logger.log_error("setup_execution", e, fatal=True)
        logger.finalize("failed")
        print(f"\n❌ FATAL ERROR during setup: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)

    # Finalize logging
    status = "completed" if all_success else "completed_with_warnings"
    log_file = logger.finalize(status)

    # Final summary for the user
    print("\n" + "="*80)
    if all_success:
        print("✅ SETUP COMPLETE. THE PROJECT IS READY.")
    else:
        print("⚠️  SETUP COMPLETE WITH WARNINGS. Review logs for details.")
    
    print("The environment is configured and the project structure is created.")
    print(f"\n📋 Setup log saved to: {log_file}")
    print(f"📋 Setup manifest: {project.paths['manifest_file']}")
    
    print("\nIn subsequent cells, load the configuration artifact to get all paths:")
    print("--------------------------------------------------------------------")
    print("import json")
    print("from pathlib import Path")
    print("")
    print("with open('INPUTYOURFILEPATHHERE/project_config.json', 'r') as f:")
    print("    config = json.load(f)")
    print("    paths = {name: Path(path) for name, path in config['paths'].items()}")
    print("--------------------------------------------------------------------")
    print("="*80)


if __name__ == '__main__':
    main()