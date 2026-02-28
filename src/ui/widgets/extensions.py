from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QLabel
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent, QColor

class ExtensionList(QListWidget):
    extensionClicked = Signal(str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)

    def mousePressEvent(self, event: QMouseEvent):
        super().mousePressEvent(event)
        item = self.itemAt(event.pos())
        if item:
            lines = item.text().split('\n')
            ext = lines[0].strip() if lines else ""
            if ext == "[no extension]": ext = ""
            
            # Simple toggle logic
            is_selected = item.foreground().color().name() != "#1e40af" # Toggle based on color
            self.extensionClicked.emit(ext, is_selected)

class ExtensionWidget(QWidget):
    # Relays the signal up
    extension_toggled = Signal(str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        
        layout.addWidget(QLabel("📊 Filter by Extension"))
        
        self.list_widget = ExtensionList()
        self.list_widget.setStyleSheet("QListWidget::item:selected { background-color: #dbeafe; color: #1e40af; }")
        self.list_widget.extensionClicked.connect(self.extension_toggled.emit)
        
        layout.addWidget(self.list_widget)
        
        self.summary_label = QLabel("No files loaded")
        self.summary_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.summary_label)

    def update_data(self, stats):
        self.list_widget.clear()
        sorted_exts = sorted(stats.items(), key=lambda x: x[1]['lines'], reverse=True)
        
        for ext, s in sorted_exts:
            if s['count'] == 0: continue
            
            ext_display = ext if ext else "[no extension]"
            sel_pct = (s['selected_count'] / s['count']) * 100 if s['count'] > 0 else 0
            
            text = f"{ext_display}\n  Files: {s['selected_count']}/{s['count']}\n  Lines: {s['selected_lines']:,}"
            item = QListWidgetItem(text)
            
            if sel_pct == 0: item.setForeground(QColor("#9ca3af"))
            elif sel_pct < 100: item.setForeground(QColor("#3b82f6"))
            else: item.setForeground(QColor("#1e40af"))
            
            self.list_widget.addItem(item)
            
        self.summary_label.setText(f"{len(sorted_exts)} extensions found")