from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QSizeGrip, 
                             QHBoxLayout, QDialog, QRadioButton, QLineEdit, QLabel)
from PyQt6.QtCore import Qt, QPoint, QRect
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QFontMetrics

class SettingsDialog(QDialog):
    def __init__(self, current_mode, current_model_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Translation Settings")
        self.setFixedSize(300, 200)
        
        layout = QVBoxLayout()
        
        # --- SETTINGS BOX ---
        layout.addWidget(QLabel("<b>Select Translation Engine:</b>"))
        
        self.radio_ollama = QRadioButton("Ollama (Requires high VRAM)")
        self.radio_simple = QRadioButton("Simple CPU Model (Low-end PCs)")
        
        if current_mode == "simple":
            self.radio_simple.setChecked(True)
        else:
            self.radio_ollama.setChecked(True)
            
        layout.addWidget(self.radio_ollama)
        layout.addWidget(self.radio_simple)
        
        # ollama model name input box
        layout.addWidget(QLabel("<b>Ollama Model Name:</b>"))
        self.model_input = QLineEdit()
        self.model_input.setText(current_model_name)
        layout.addWidget(self.model_input)
        
        # disable the input box if "Simple" is selected
        self.radio_simple.toggled.connect(
            lambda: self.model_input.setDisabled(self.radio_simple.isChecked())
        )
        self.model_input.setDisabled(self.radio_simple.isChecked())
        
        # save button
        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.accept)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)


class OverlayWindow(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setGeometry(100, 100, 500, 700) 

        # list for holding the coordinates and english text to draw
        self.translations = []

        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.addStretch() 

        control_layout = QHBoxLayout()
        
        self.translate_btn = QPushButton("Translate")
        self.translate_btn.setStyleSheet("""
            background-color: #ff4757; color: white; font-weight: bold; 
            padding: 8px; border-radius: 4px;
        """)
        control_layout.addWidget(self.translate_btn)

        # settings button
        self.settings_btn = QPushButton("Settings")
        self.settings_btn.setStyleSheet("""
            background-color: #747d8c; color: white; font-weight: bold; 
            padding: 8px; border-radius: 4px;
        """)
        control_layout.addWidget(self.settings_btn)

        self.exit_btn = QPushButton("Exit")
        self.exit_btn.setStyleSheet("""
            background-color: #2f3542; color: white; font-weight: bold; 
            padding: 8px; border-radius: 4px;
        """)
        self.exit_btn.clicked.connect(self.close) 
        control_layout.addWidget(self.exit_btn)

        self.size_grip = QSizeGrip(self)
        control_layout.addWidget(self.size_grip, 0, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight)

        layout.addLayout(control_layout)
        self.old_pos = QPoint()

    # NEW
    def set_translations(self, translation_data):
        """Updates the list of text to draw and triggers a window repaint."""
        self.translations = translation_data
        self.update() # tell pyqt to run paintEvent again

    def paintEvent(self, event):
        painter = QPainter(self)
        
        # draw red frame, make invisible background
        pen = QPen(QColor(255, 71, 87), 3)
        painter.setPen(pen)
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)
        painter.fillRect(1, 1, self.width() - 2, self.height() - 2, QColor(0, 0, 0, 1))

        # display translation function
        for item in self.translations:
            x, y, w, h = item['box']
            text = item['english_text']
            
            # solid white box over the original japanese text
            painter.fillRect(x, y, w, h, QColor(255, 255, 255))
            
            # font for english
            painter.setPen(QColor(0, 0, 0)) # Black text
            font = QFont("Arial", 11, QFont.Weight.Bold)
            painter.setFont(font)
            
            # makes the texts show inside the box, use TextWordWrap so it fits the bubble
            rect = QRect(x, y, w, h)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, text)

    # mouse event for dragging
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if not self.old_pos.isNull():
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = QPoint()

    