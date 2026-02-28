from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QComboBox
from PySide6.QtCore import Signal

class ControlsWidget(QWidget):
    # Signals to notify the Main Window
    select_folder_clicked = Signal()
    backup_clicked = Signal()
    expand_clicked = Signal()
    collapse_clicked = Signal()
    select_all_clicked = Signal()   # New
    unselect_all_clicked = Signal() # New
    project_type_changed = Signal(str) # Emits the profile key (e.g. "Python")

    def __init__(self, profiles_map, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Select Button
        self.btn_select = QPushButton("📂 Select Folder")
        self.btn_select.setStyleSheet("""
            QPushButton { background-color: #10b981; color: white; font-weight: bold; padding: 6px 12px; border-radius: 4px; }
            QPushButton:hover { background-color: #059669; }
            QPushButton:disabled { background-color: #9ca3af; }
        """)
        self.btn_select.clicked.connect(self.select_folder_clicked.emit)

        # Project Type Dropdown
        lbl_type = QLabel("Project Type:")
        lbl_type.setStyleSheet("font-weight: bold; color: #374151; margin-left: 10px;")
        
        self.combo_type = QComboBox()
        self.combo_type.setMinimumWidth(150)
        self.combo_type.addItem("Universal (All Files)", "ALL")
        for name in profiles_map.keys():
            self.combo_type.addItem(f"{name} Project", name)
        
        self.combo_type.currentIndexChanged.connect(
            lambda: self.project_type_changed.emit(self.combo_type.currentData())
        )

        # Tree View Controls
        self.btn_expand = QPushButton("↙ Expand")
        self.btn_expand.clicked.connect(self.expand_clicked.emit)
        
        self.btn_collapse = QPushButton("↘ Collapse")
        self.btn_collapse.clicked.connect(self.collapse_clicked.emit)

        # Selection Controls (New)
        self.btn_select_all = QPushButton("✓ Select All")
        self.btn_select_all.clicked.connect(self.select_all_clicked.emit)
        
        self.btn_unselect_all = QPushButton("✕ Unselect All")
        self.btn_unselect_all.clicked.connect(self.unselect_all_clicked.emit)

        # Backup Button
        self.btn_backup = QPushButton("💾 Create Backup")
        self.btn_backup.setStyleSheet("""
            QPushButton { background-color: #8b5cf6; color: white; font-weight: bold; padding: 6px 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #7c3aed; }
            QPushButton:disabled { background-color: #c4b5fd; }
        """)
        self.btn_backup.clicked.connect(self.backup_clicked.emit)

        # Add to Layout
        layout.addWidget(self.btn_select)
        layout.addWidget(lbl_type)
        layout.addWidget(self.combo_type)
        layout.addSpacing(10)
        layout.addWidget(self.btn_expand)
        layout.addWidget(self.btn_collapse)
        layout.addSpacing(5)
        layout.addWidget(self.btn_select_all)
        layout.addWidget(self.btn_unselect_all)
        layout.addStretch()
        layout.addWidget(self.btn_backup)

    def set_enabled(self, enabled):
        self.btn_select.setEnabled(enabled)
        self.btn_backup.setEnabled(enabled)
        self.combo_type.setEnabled(enabled)
        self.btn_expand.setEnabled(enabled)
        self.btn_collapse.setEnabled(enabled)
        self.btn_select_all.setEnabled(enabled)
        self.btn_unselect_all.setEnabled(enabled)