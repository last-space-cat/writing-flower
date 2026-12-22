import sys
from recognition import recognize_handwriting
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFileDialog,
    QTextEdit
    
)

from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QTimer, QThread, Signal

class RecognitionWorker(QThread):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, image_path):
        super().__init__()
        self.image_path = image_path

    def run(self):
        try:
            text = recognize_handwriting(self.image_path)
            self.finished.emit(text)
        except Exception as e:
            self.error.emit(f"Ошибка распознавания: {e}")

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Распознавание текстов")
        self.resize(1000, 650)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        self.image_label = QLabel("Изображение не выбрано")

        self.image_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.image_label.setMinimumSize(600, 350)
        self.setAcceptDrops(True)

        self.image_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #cccccc;
            }
        """)

        main_layout.addWidget(self.image_label)

        button_layout = QHBoxLayout()

        self.open_button = QPushButton("Открыть")
        self.recognize_button = QPushButton("Распознать")
        self.save_button = QPushButton("Сохранить в файл")
        self.copy_button = QPushButton("Копировать")
        self.clear_button = QPushButton("Очистить")

        button_layout.addWidget(self.open_button)
        button_layout.addWidget(self.recognize_button)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.copy_button)
        button_layout.addWidget(self.clear_button)

        main_layout.addLayout(button_layout)

        self.output = QTextEdit()
        self.output.setPlaceholderText(
            "Распознанный текст появится здесь..."
        )

        self.output.setMaximumHeight(120)

        main_layout.addWidget(self.output)

        self.open_button.clicked.connect(self.open_image)
        self.clear_button.clicked.connect(self.clear)
        self.recognize_button.clicked.connect(self.recognize)
        self.save_button.clicked.connect(self.save_text)
        self.copy_button.clicked.connect(self.copy_text)

        self.current_image = None
        self.worker = None

    def load_image(self, filename):
        self.current_image = filename
        pixmap = QPixmap(filename)

        self.image_label.setPixmap(
            pixmap.scaled(
                self.image_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def open_image(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if filename:
            self.load_image(filename)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].toLocalFile().lower().endswith((".png", ".jpg", ".jpeg")):
                event.acceptProposedAction()
                return
        event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            filename = urls[0].toLocalFile()
            if filename.lower().endswith((".png", ".jpg", ".jpeg")):
                self.load_image(filename)

    def set_buttons_enabled(self, enabled):
        self.open_button.setEnabled(enabled)
        self.recognize_button.setEnabled(enabled)
        self.save_button.setEnabled(enabled)
        self.copy_button.setEnabled(enabled)
        self.clear_button.setEnabled(enabled)
        self.setAcceptDrops(enabled)

    def recognize(self):
        if self.current_image is None:
            self.output.setText("Пожалуйста, выберите изображение.")
            return

        self.output.setText("Изображение обрабатывается...")
        self.set_buttons_enabled(False)

        self.worker = RecognitionWorker(self.current_image)
        self.worker.finished.connect(self.on_recognition_finished)
        self.worker.error.connect(self.on_recognition_error)
        self.worker.start()

    def on_recognition_finished(self, text):
        self.output.setText(text)
        self.set_buttons_enabled(True)

    def on_recognition_error(self, error_message):
        self.output.setText(error_message)
        self.set_buttons_enabled(True)

    def clear(self):

        self.current_image = None

        self.image_label.clear()
        self.image_label.setText("Изображение не выбрано")

        self.output.clear()

    def save_text(self):
        text = self.output.toPlainText().strip()

        if not text or text in ("Пожалуйста, выберите изображение.", "Изображение обрабатывается...", "Текст не найден"):
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить текст",
            "recognized_text.txt",
            "Text Files (*.txt);;All Files (*)"
        )

        if filename:
            with open(filename, "w", encoding="utf-8") as file:
                file.write(text)        

    def copy_text(self):
        text = self.output.toPlainText().strip()

        if not text or text in ("Пожалуйста, выберите изображение.", "Изображение обрабатывается...", "Текст не найден"):
            return

        QApplication.clipboard().setText(text)

        self.copy_button.setText("Скопировано!")
        QTimer.singleShot(1500, lambda: self.copy_button.setText("Копировать"))

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
