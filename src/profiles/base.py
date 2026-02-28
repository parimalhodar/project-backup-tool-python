from typing import Set

class LanguageProfile:
    """Base class for language-specific file filtering configurations."""
    
    def __init__(self, name: str):
        self.name = name
        self.extensions: Set[str] = set()
        self.ignore_dirs: Set[str] = set()
        self.ignore_files: Set[str] = set()

    def add_extensions(self, *args):
        self.extensions.update(args)

    def add_ignore_dirs(self, *args):
        self.ignore_dirs.update(args)

    def add_ignore_files(self, *args):
        self.ignore_files.update(args)