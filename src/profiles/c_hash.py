from .base import LanguageProfile

class CSharpProfile(LanguageProfile):
    def __init__(self):
        super().__init__("C#")
        
        # Source code and Configuration
        self.add_extensions(
            ".cs", ".xaml", ".csproj", ".sln", 
            ".config", ".json", ".xml", ".resx", 
            ".cshtml", ".razor", ".axaml", ".sshtml",
            ".user", ".md", ".txt"
        )

        # Visual Studio & Build directories to skip
        self.add_ignore_dirs(
            "bin", "obj", ".vs", ".vscode", ".idea",
            "packages", "Debug", "Release", "x64", "x86",
            "TestResults", ".git"
        )

        # Specific files to skip
        self.add_ignore_files(
            "*.suo", "*.userosscache", "*.sln.docstates",
            "*.pdb", "*.cache", "*.dll", "*.exe", 
            "Thumbs.db", ".DS_Store"
        )