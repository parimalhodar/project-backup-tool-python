from .base import LanguageProfile

class PythonProfile(LanguageProfile):
    def __init__(self):
        super().__init__("Python")
        
        # Code and Data
        self.add_extensions(
            ".py", ".pyw", ".pyi", 
            ".ini", ".cfg", ".toml", ".yaml", ".yml",
            ".json", ".md", ".txt", ".ipynb"
        )

        # Virtual Envs and Caches to skip
        self.add_ignore_dirs(
            "__pycache__", "venv", ".venv", "env", ".env",
            "dist", "build", "*.egg-info",
            ".pytest_cache", ".mypy_cache", ".tox",
            ".git", ".idea", ".vscode"
        )

        # Compiled files to skip
        self.add_ignore_files(
            "*.pyc", "*.pyo", "*.pyd", 
            ".coverage", ".DS_Store"
        )