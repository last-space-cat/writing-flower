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
from PySide6.QtCore import Qt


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
        self.clear_button = QPushButton("Очистить")

        button_layout.addWidget(self.open_button)
        button_layout.addWidget(self.recognize_button)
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

        self.current_image = None

    def open_image(self):

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg)"
        )

        if filename:

            self.current_image = filename

            pixmap = QPixmap(filename)

            self.image_label.setPixmap(
                pixmap.scaled(
                    self.image_label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

    def recognize(self):

        if self.current_image is None:
            self.output.setText("Пожалуйста, выберите изображение.")
            return

        self.output.setText("Изображение обрабатывается...")
        self.output.setText(recognize_handwriting(self.current_image))

    def clear(self):

        self.current_image = None

        self.image_label.clear()
        self.image_label.setText("Изображение не выбрано")

        self.output.clear()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
