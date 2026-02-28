# src/worker.py
import os
import fnmatch
from PySide6.QtCore import QThread, Signal, QObject

# Import profiles
from .profiles.c_hash import CSharpProfile
from .profiles.python import PythonProfile
from .profiles.react import ReactProfile
from .profiles.rust import RustProfile

class FileLoader(QObject):
    """Worker thread for loading files to prevent UI hanging"""
    progress = Signal(int, int, str)  # current, total, current_file
    file_loaded = Signal(str, int, str)  # file_path, line_count, extension
    finished = Signal()
    error = Signal(str)

    def __init__(self, folder_path):
        super().__init__()
        self.folder_path = folder_path
        self._is_running = True
        
        # Load and merge all profiles
        self.profiles = [
            CSharpProfile(),
            PythonProfile(),
            ReactProfile(),
            RustProfile()
        ]
        
        # Aggregate sets for O(1) lookups
        self.valid_extensions = set()
        self.skip_dirs = set()
        self.skip_files_patterns = set()

        for p in self.profiles:
            self.valid_extensions.update(p.extensions)
            self.skip_dirs.update(p.ignore_dirs)
            self.skip_files_patterns.update(p.ignore_files)

    def stop(self):
        self._is_running = False

    def run(self):
        try:
            files_to_process = []
            
            # First, collect all files
            for root, dirs, files in os.walk(self.folder_path):
                if not self._is_running:
                    break
                    
                # 1. Filter Directories in-place
                # Remove directories that match skip_dirs
                dirs[:] = [d for d in dirs if d not in self.skip_dirs]
                
                # 2. Process Files
                for file in files:
                    if not self._is_running:
                        break
                        
                    # Check if file matches any skip pattern (e.g., *.log, Thumbs.db)
                    should_skip = False
                    for pattern in self.skip_files_patterns:
                        if fnmatch.fnmatch(file, pattern):
                            should_skip = True
                            break
                    if should_skip:
                        continue
                    
                    # Check Extension
                    ext = os.path.splitext(file.lower())[1]
                    
                    # If extension matches one of our profiles
                    if ext in self.valid_extensions:
                        files_to_process.append((os.path.join(root, file), ext))
            
            # Process files (Count lines)
            total_files = len(files_to_process)
            for idx, (file_path, ext) in enumerate(files_to_process, 1):
                if not self._is_running:
                    break
                    
                try:
                    # Try UTF-8
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        lines = sum(1 for _ in f)
                    self.file_loaded.emit(file_path, lines, ext)
                except Exception:
                    # Fallback
                    try:
                        with open(file_path, "r", encoding="latin-1", errors="ignore") as f:
                            lines = sum(1 for _ in f)
                        self.file_loaded.emit(file_path, lines, ext)
                    except:
                        self.file_loaded.emit(file_path, 0, ext)
                
                self.progress.emit(idx, total_files, os.path.basename(file_path))
            
            if self._is_running:
                self.finished.emit()
            
        except Exception as e:
            if self._is_running:
                self.error.emit(str(e))