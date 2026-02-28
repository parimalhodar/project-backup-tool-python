from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, QProgressBar

class StatsWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px;")
        layout = QHBoxLayout(self)
        
        # Total Lines
        self.lbl_total_lines = self._create_stat_label("Total Lines", "0", "#1e40af")
        layout.addWidget(self.lbl_total_lines['container'])
        
        # Selected Files
        self.lbl_files = self._create_stat_label("Selected Files", "0", "#0ea5e9")
        layout.addWidget(self.lbl_files['container'])
        
        # Progress Bar
        progress_container = QWidget()
        pc_layout = QVBoxLayout(progress_container)
        pc_layout.setContentsMargins(0,0,0,0)
        pc_layout.setSpacing(2)
        
        self.lbl_status = QLabel("Ready")
        self.lbl_status.setStyleSheet("font-size: 10px; color: #6b7280;")
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setVisible(False)
        
        pc_layout.addWidget(self.lbl_status)
        pc_layout.addWidget(self.progress_bar)
        
        layout.addWidget(progress_container, 1) # 1 = stretch factor

    def _create_stat_label(self, title, default, color):
        container = QWidget()
        l = QVBoxLayout(container)
        l.setContentsMargins(0,0,0,0)
        l.setSpacing(0)
        
        t = QLabel(title)
        t.setStyleSheet("font-size: 10px; color: #4b5563; font-weight: bold;")
        
        v = QLabel(default)
        v.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {color};")
        
        l.addWidget(t)
        l.addWidget(v)
        return {'container': container, 'value_label': v}

    def update_stats(self, lines, files):
        self.lbl_total_lines['value_label'].setText(f"{lines:,}")
        self.lbl_files['value_label'].setText(f"{files:,}")

    def set_progress(self, current, total, text=None):
        if not self.progress_bar.isVisible():
            self.progress_bar.setVisible(True)
        
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
        if text:
            self.lbl_status.setText(text)

    def finish_loading(self):
        self.progress_bar.setVisible(False)
        self.lbl_status.setText("Done")