import os
from PySide6.QtWidgets import QTreeWidget, QTreeWidgetItem, QHeaderView
from PySide6.QtCore import Qt, Signal

class FileTreeWidget(QTreeWidget):
    item_checked = Signal() # Emitted when user checks/unchecks a box

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHeaderLabels(["Name", "Type", "Lines"])
        self.setColumnWidth(0, 400)
        self.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.itemChanged.connect(self._handle_item_changed)
        
        # Optimization: Map file paths to TreeItems for O(1) lookups
        self.item_map = {}
        self._block_internal_signals = False

    def clear_data(self):
        self.clear()
        self.item_map.clear()

    def build_structure(self, root_path):
        """Recursively builds the visual folder structure."""
        self._block_internal_signals = True
        self.clear_data()
        root_item = self.invisibleRootItem()
        self._recursive_build(root_path, root_item)
        self.expandAll()
        self._block_internal_signals = False

    def _recursive_build(self, path, parent_item):
        try:
            # Files/Folders to visually skip immediately
            skip_visual = {"bin", "obj", ".git", ".vs", "node_modules", "target", "__pycache__", "dist", "build", ".idea"}
            
            entries = sorted(os.scandir(path), key=lambda e: (not e.is_file(), e.name.lower()))
            
            for entry in entries:
                if entry.name in skip_visual: continue
                
                if entry.is_dir():
                    item = QTreeWidgetItem(parent_item, [entry.name, "📁", "..."])
                    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
                    item.setCheckState(0, Qt.CheckState.Checked)
                    item.setData(0, Qt.ItemDataRole.UserRole, entry.path)
                    self._recursive_build(entry.path, item)
                else:
                    item = QTreeWidgetItem(parent_item, [entry.name, "📄", "..."])
                    item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    item.setCheckState(0, Qt.CheckState.Checked)
                    item.setData(0, Qt.ItemDataRole.UserRole, entry.path)
                    
                    # Store for O(1) access
                    norm_path = os.path.normcase(entry.path)
                    self.item_map[norm_path] = item
        except PermissionError:
            pass

    def update_file_line_count(self, file_path, count):
        """Updates a specific file's line count efficiently."""
        norm_path = os.path.normcase(file_path)
        item = self.item_map.get(norm_path)
        if item:
            item.setText(2, f"{count:,}")

    def apply_filter(self, profile, filter_type):
        """Checks/Unchecks items based on the profile."""
        self.blockSignals(True)
        for path, item in self.item_map.items():
            if filter_type == "ALL":
                item.setCheckState(0, Qt.CheckState.Checked)
            elif profile:
                ext = os.path.splitext(path.lower())[1]
                if ext in profile.extensions:
                    item.setCheckState(0, Qt.CheckState.Checked)
                else:
                    item.setCheckState(0, Qt.CheckState.Unchecked)
        self.blockSignals(False)
        self.item_checked.emit()

    def set_all_checked_state(self, checked: bool):
        """Recursively sets the check state for every item in the tree."""
        self.blockSignals(True)
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        
        def _set_check_recursive(item):
            item.setCheckState(0, state)
            for i in range(item.childCount()):
                _set_check_recursive(item.child(i))

        for i in range(self.topLevelItemCount()):
            _set_check_recursive(self.topLevelItem(i))
            
        self.blockSignals(False)
        self.item_checked.emit()

    def update_folder_counts(self, file_line_counts):
        """Recalculates folder line sums."""
        return self._recurse_folder_counts(self.invisibleRootItem(), file_line_counts)

    def _recurse_folder_counts(self, item, file_line_counts):
        total = 0
        for i in range(item.childCount()):
            child = item.child(i)
            path = child.data(0, Qt.ItemDataRole.UserRole)
            
            if path and os.path.isfile(path):
                if child.checkState(0) == Qt.CheckState.Checked:
                    total += file_line_counts.get(path, 0)
            else:
                total += self._recurse_folder_counts(child, file_line_counts)
        
        # Update folder display
        if item != self.invisibleRootItem() and item.childCount() > 0:
            item.setText(2, f"{total:,}")
        
        return total

    def _handle_item_changed(self, item, column):
        if not self._block_internal_signals and column == 0:
            self.item_checked.emit()

    def get_selected_files(self):
        """Returns list of selected file paths."""
        selected = []
        for path, item in self.item_map.items():
            if item.checkState(0) == Qt.CheckState.Checked:
                # Retrieve original path from item data (not normalized key)
                selected.append(item.data(0, Qt.ItemDataRole.UserRole))
        return selected

    def bulk_check(self, extensions, select):
        """Used by ExtensionWidget clicks."""
        self.blockSignals(True)
        for path, item in self.item_map.items():
            ext = os.path.splitext(path.lower())[1]
            if extensions == "ALL":
                 item.setCheckState(0, Qt.CheckState.Checked)
            elif (extensions == '' and ext == '') or ext in extensions:
                 item.setCheckState(0, Qt.CheckState.Checked if select else Qt.CheckState.Unchecked)
        self.blockSignals(False)
        self.item_checked.emit()