from .base import LanguageProfile

class ReactProfile(LanguageProfile):
    def __init__(self):
        super().__init__("React/Web")
        
        # Component and Style files
        self.add_extensions(
            ".js", ".jsx", ".ts", ".tsx",
            ".html", ".css", ".scss", ".sass", ".less",
            ".json", ".svg", ".md", ".txt"
        )

        # Dependencies and Build folders to skip
        self.add_ignore_dirs(
            "node_modules", "build", "dist", "public",
            ".next", ".docusaurus", "coverage",
            ".git", ".vscode", ".idea"
        )

        # Lock files and system files to skip
        self.add_ignore_files(
            "yarn.lock", "package-lock.json", "pnpm-lock.yaml",
            ".DS_Store", "Thumbs.db", "*.log"
        )