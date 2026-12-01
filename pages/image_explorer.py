# from pages.image_explorer import ImageExplorerPage
import os

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QListWidget,
    QFileDialog,
    QSplitter,
)

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap


class ImageExplorerPage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.image_files = []
        self.current_image = None

        self.init_ui()

    def init_ui(self):

        # Main layout
        main_layout = QVBoxLayout(self)

        # Header
        title = QLabel("Image Explorer")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Browse, inspect and explore your computer vision datasets."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Folder selection button
        self.folder_button = QPushButton("Select Dataset Folder")
        self.folder_button.clicked.connect(self.select_folder)

        main_layout.addWidget(self.folder_button)

        # Main content splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Image list
        self.image_list = QListWidget()
        self.image_list.currentRowChanged.connect(
            self.display_selected_image
        )

        splitter.addWidget(self.image_list)

        # Preview section
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)

        self.image_preview = QLabel("Select an image to preview")
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setMinimumSize(400, 350)
        self.image_preview.setObjectName("imagePreview")

        self.image_information = QLabel("Image information will appear here")
        self.image_information.setObjectName("panelText")

        preview_layout.addWidget(self.image_preview, 1)
        preview_layout.addWidget(self.image_information)

        splitter.addWidget(preview_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)

        main_layout.addWidget(splitter, 1)

    def select_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Dataset Folder"
        )

        if not folder:
            return

        self.image_list.clear()
        self.image_files.clear()

        supported_formats = (
            ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"
        )

        for filename in sorted(os.listdir(folder)):

            if filename.lower().endswith(supported_formats):

                image_path = os.path.join(folder, filename)

                self.image_files.append(image_path)
                self.image_list.addItem(filename)

        if self.image_files:
            self.image_list.setCurrentRow(0)
        else:
            self.image_preview.setText("No supported images found")
            self.image_information.setText("")

    def display_selected_image(self, index):

        if index < 0 or index >= len(self.image_files):
            return

        image_path = self.image_files[index]

        pixmap = QPixmap(image_path)

        if pixmap.isNull():
            self.image_preview.setText("Unable to load image")
            return

        self.current_image = pixmap

        scaled_pixmap = pixmap.scaled(
            self.image_preview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.image_preview.setPixmap(scaled_pixmap)

        self.image_information.setText(
            f"Filename: {os.path.basename(image_path)}\n"
            f"Dimensions: {pixmap.width()} × {pixmap.height()}\n"
            f"Format: {os.path.splitext(image_path)[1].upper()}"
        )
