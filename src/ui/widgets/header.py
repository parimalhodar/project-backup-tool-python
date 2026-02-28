import os
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

class HeaderWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Main layout for the header strip
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # --- Left Side: Title and Subtitle ---
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)

        self.title_label = QLabel("📁 Universal Project Backup Tool")
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e40af;")
        
        self.subtitle_label = QLabel("• Supports C#, Python, React, Rust • Smart Filtering • Line Counting")
        self.subtitle_label.setStyleSheet("color: #6b7280; font-size: 11px;")
        
        title_layout.addWidget(self.title_label)
        title_layout.addWidget(self.subtitle_label)

        # --- Right Side: Folder Display Badge ---
        self.folder_label = QLabel("No folder selected")
        self.folder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Default styling (Inactive gray)
        self.default_style = """
            QLabel {
                color: #6b7280; 
                background-color: #f3f4f6; 
                font-weight: bold; 
                font-size: 12px;
                padding: 6px 12px; 
                border-radius: 6px;
                border: 1px solid #e5e7eb;
            }
        """
        self.folder_label.setStyleSheet(self.default_style)

        # Add widgets to main layout
        layout.addWidget(title_container)
        layout.addStretch() # Pushes the folder label to the right
        layout.addWidget(self.folder_label)

    def set_folder(self, path: str):
        """
        Updates the header to show the name of the selected project folder.
        """
        if path and os.path.isdir(path):
            # Extract just the folder name (e.g., "backend" from "C:/projects/backend")
            # os.path.normpath handles slash consistency across OS
            folder_name = os.path.basename(os.path.normpath(path))
            
            self.folder_label.setText(f"📂 Project: {folder_name}")
            self.folder_label.setToolTip(path) # Show full path on mouse hover
            
            # Change style to indicate active state (Green success style)
            self.folder_label.setStyleSheet("""
                QLabel {
                    color: #065f46; 
                    background-color: #d1fae5; 
                    font-weight: bold; 
                    font-size: 13px;
                    padding: 8px 16px; 
                    border-radius: 6px;
                    border: 1px solid #34d399;
                }
            """)
        else:
            # Reset to default state
            self.folder_label.setText("No folder selected")
            self.folder_label.setToolTip("")
            self.folder_label.setStyleSheet(self.default_style)