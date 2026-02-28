import os
from collections import defaultdict
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QSplitter, QFileDialog, 
    QMessageBox, QApplication
)
from PySide6.QtCore import QSettings, QThread, Qt

# Local Imports
from src.worker import FileLoader
from src.profiles import get_profile_map
from src.ui.widgets.header import HeaderWidget
from src.ui.widgets.controls import ControlsWidget
from src.ui.widgets.stats import StatsWidget
from src.ui.widgets.file_tree import FileTreeWidget
from src.ui.widgets.extensions import ExtensionWidget

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Project Backup Tool – Multi-Language Support")
        self.resize(1600, 900)
        self.setAcceptDrops(True)

        # 1. Initialize Settings
        self.settings = QSettings("BackupTool", "ProjectBackup")
        
        # Load last known paths
        self.last_folder = self.settings.value("last_folder", os.path.expanduser("~/Documents"))
        self.last_save_dir = self.settings.value("last_save_dir", os.path.expanduser("~/Documents"))

        # State Data
        self.base_dir = ""
        self.file_line_counts = {}
        self.profiles = get_profile_map()
        
        self.loader_thread = None
        self.loader_worker = None
        self.is_loading = False

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # Header
        self.header = HeaderWidget()
        main_layout.addWidget(self.header)

        # Controls
        self.controls = ControlsWidget(self.profiles)
        main_layout.addWidget(self.controls)

        # Statistics
        self.stats = StatsWidget()
        main_layout.addWidget(self.stats)

        # Content (Tree + Extensions)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        self.tree = FileTreeWidget()
        splitter.addWidget(self.tree)
        
        self.extensions = ExtensionWidget()
        splitter.addWidget(self.extensions)
        
        splitter.setSizes([1000, 400])
        main_layout.addWidget(splitter, 1)

    def _connect_signals(self):
        self.controls.select_folder_clicked.connect(self.select_folder)
        self.controls.backup_clicked.connect(self.create_backup)
        self.controls.expand_clicked.connect(self.tree.expandAll)
        self.controls.collapse_clicked.connect(self.tree.collapseAll)
        self.controls.project_type_changed.connect(self._on_project_type_changed)
        
        # New selection connections
        self.controls.select_all_clicked.connect(lambda: self.tree.set_all_checked_state(True))
        self.controls.unselect_all_clicked.connect(lambda: self.tree.set_all_checked_state(False))
        
        self.tree.item_checked.connect(self._recalculate_stats)
        self.extensions.extension_toggled.connect(self._on_extension_toggled)

    # --- Loading Logic ---
    def select_folder(self):
        start_path = str(self.last_folder)
        folder = QFileDialog.getExistingDirectory(self, "Select Project Folder", start_path)
        if folder:
            self.load_folder(folder)

    def load_folder(self, folder_path):
        self._stop_loader()
        self.base_dir = folder_path
        
        self.last_folder = folder_path
        self.settings.setValue("last_folder", folder_path)
        
        self.header.set_folder(folder_path)
        self.controls.set_enabled(False)
        self.file_line_counts.clear()
        self.tree.build_structure(folder_path) 
        
        self.is_loading = True
        self.loader_thread = QThread()
        self.loader_worker = FileLoader(folder_path)
        self.loader_worker.moveToThread(self.loader_thread)
        
        self.loader_worker.progress.connect(self.stats.set_progress)
        self.loader_worker.file_loaded.connect(self._on_file_loaded)
        self.loader_worker.finished.connect(self._on_loading_finished)
        self.loader_thread.started.connect(self.loader_worker.run)
        
        self.loader_thread.start()

    def _on_file_loaded(self, path, lines, ext):
        self.file_line_counts[path] = lines
        self.tree.update_file_line_count(path, lines)

    def _on_loading_finished(self):
        self.is_loading = False
        self.controls.set_enabled(True)
        self.stats.finish_loading()
        
        if self.loader_thread is not None:
            self.loader_thread.quit()
        
        self._on_project_type_changed(self.controls.combo_type.currentData())

    def _stop_loader(self):
        if self.loader_worker: 
            self.loader_worker.stop()
        if self.loader_thread: 
            self.loader_thread.quit()
            self.loader_thread.wait(500)
        self.is_loading = False

    # --- Calculation Logic ---
    def _recalculate_stats(self):
        if self.is_loading: return
        
        total_lines = self.tree.update_folder_counts(self.file_line_counts)
        ext_stats = defaultdict(lambda: {'count': 0, 'lines': 0, 'selected_count': 0, 'selected_lines': 0})
        
        for path, item in self.tree.item_map.items():
            ext = os.path.splitext(path.lower())[1]
            lines = self.file_line_counts.get(path, 0)
            is_checked = item.checkState(0) == Qt.CheckState.Checked
            
            ext_stats[ext]['count'] += 1
            ext_stats[ext]['lines'] += lines
            if is_checked:
                ext_stats[ext]['selected_count'] += 1
                ext_stats[ext]['selected_lines'] += lines

        selected_files_count = sum(s['selected_count'] for s in ext_stats.values())
        self.stats.update_stats(total_lines, selected_files_count)
        self.extensions.update_data(ext_stats)

    # --- Interaction Handlers ---
    def _on_project_type_changed(self, type_key):
        profile = self.profiles.get(type_key)
        self.tree.apply_filter(profile, type_key)
        self._recalculate_stats()

    def _on_extension_toggled(self, ext, select):
        target = {ext} if ext else {""} 
        self.tree.bulk_check(target, select)
        self._recalculate_stats()

    def create_backup(self):
        files = self.tree.get_selected_files()
        if not files:
            QMessageBox.warning(self, "No files", "No files selected.")
            return

        folder_name = os.path.basename(self.base_dir) if self.base_dir else "Project"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"Backup_{folder_name}_{timestamp}.txt"
        
        start_path = os.path.join(str(self.last_save_dir), default_filename)

        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Backup", start_path, "Text Files (*.txt)"
        )
        
        if save_path:
            new_dir = os.path.dirname(save_path)
            self.last_save_dir = new_dir
            self.settings.setValue("last_save_dir", new_dir)

            try:
                self._write_backup_file(save_path, files)
                QMessageBox.information(self, "Success", f"Backup saved to:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _write_backup_file(self, save_path, files):
        with open(save_path, "w", encoding="utf-8") as out:
            out.write(f"PROJECT BACKUP: {self.base_dir}\n")
            out.write(f"DATE: {datetime.now()}\n")
            out.write(f"FILES: {len(files)}\n\n")
            
            for fpath in files:
                rel = os.path.relpath(fpath, self.base_dir)
                out.write(f"{'='*50}\nFILE: {rel}\n{'='*50}\n")
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        out.write(content + "\n\n")
                except Exception as e:
                    out.write(f"[Error reading file: {e}]\n\n")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls(): event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.isdir(path):
                self.load_folder(path)
                return