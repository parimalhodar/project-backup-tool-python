from .base import LanguageProfile

class RustProfile(LanguageProfile):
    def __init__(self):
        super().__init__("Rust")
        
        # Rust Source and Config
        self.add_extensions(
            ".rs", ".toml", ".lock",
            ".md", ".txt"
        )

        # Build directory (Cargo target is usually huge)
        self.add_ignore_dirs(
            "target", ".git", ".vscode", ".idea"
        )

        # Binary artifacts
        self.add_ignore_files(
            "*.rlib", "*.so", "*.dll", "*.exe", 
            "*.pdb", ".DS_Store"
        )