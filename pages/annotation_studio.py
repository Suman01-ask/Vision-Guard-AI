
from pathlib import Path

from PySide6.QtCore import Qt, QRectF, Signal
from PySide6.QtGui import QPixmap, QPainter, QPen, QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QListWidget,
    QComboBox,
    QSplitter,
    QMessageBox,
    QInputDialog,
)


CLASS_NAMES = {
    0: "crazing",
    1: "inclusion",
    2: "patches",
    3: "pitted_surface",
    4: "rolled_in_scale",
    5: "scratches",
}

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"
}


class AnnotationCanvas(QWidget):

    box_created = Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(500, 400)
        self.setMouseTracking(True)

        self.pixmap = QPixmap()
        self.annotations = []

        self.drawing = False
        self.start_point = None
        self.current_point = None

        self.image_rect = QRectF()

    def set_image(self, image_path):

        self.pixmap = QPixmap(str(image_path))
        self.update()

    def set_annotations(self, annotations):

        self.annotations = annotations
        self.update()

    def get_image_rect(self):

        if self.pixmap.isNull():
            return QRectF()

        image_width = self.pixmap.width()
        image_height = self.pixmap.height()

        scale = min(
            self.width() / image_width,
            self.height() / image_height
        )

        display_width = image_width * scale
        display_height = image_height * scale

        x = (self.width() - display_width) / 2
        y = (self.height() - display_height) / 2

        return QRectF(
            x,
            y,
            display_width,
            display_height
        )

    def widget_to_normalized(self, point):

        rect = self.image_rect

        if rect.isNull() or not rect.contains(point):
            return None

        x = (point.x() - rect.x()) / rect.width()
        y = (point.y() - rect.y()) / rect.height()

        return (
            max(0.0, min(1.0, x)),
            max(0.0, min(1.0, y))
        )

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#111A26"))

        if self.pixmap.isNull():
            painter.setPen(QColor("#AAB3BF"))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Select an image to begin annotation"
            )
            return

        self.image_rect = self.get_image_rect()

        painter.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform
        )

        painter.drawPixmap(
            self.image_rect,
            self.pixmap,
            QRectF(self.pixmap.rect())
        )

        # Draw existing bounding boxes
        for annotation in self.annotations:

            class_id, cx, cy, width, height = annotation

            box_width = width * self.image_rect.width()
            box_height = height * self.image_rect.height()

            x = (
                self.image_rect.x()
                + (cx * self.image_rect.width())
                - box_width / 2
            )

            y = (
                self.image_rect.y()
                + (cy * self.image_rect.height())
                - box_height / 2
            )

            color = QColor("#38D996")

            painter.setPen(QPen(color, 2))
            painter.drawRect(
                QRectF(x, y, box_width, box_height)
            )

            class_name = CLASS_NAMES.get(
                class_id, f"Class {class_id}"
            )

            painter.fillRect(
                QRectF(x, y - 22, 120, 22),
                color
            )

            painter.setPen(QColor("#101820"))
            painter.drawText(
                int(x + 5),
                int(y - 7),
                class_name
            )

        # Draw current mouse selection
        if self.drawing and self.start_point and self.current_point:

            painter.setPen(
                QPen(
                    QColor("#FFB84D"),
                    2,
                    Qt.PenStyle.DashLine
                )
            )

            painter.drawRect(
                QRectF(
                    self.start_point,
                    self.current_point
                ).normalized()
            )

    def mousePressEvent(self, event):

        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.pixmap.isNull():
            return

        self.image_rect = self.get_image_rect()

        if not self.image_rect.contains(event.position()):
            return

        self.drawing = True
        self.start_point = event.position()
        self.current_point = event.position()

        self.update()

    def mouseMoveEvent(self, event):

        if self.drawing:
            self.current_point = event.position()
            self.update()

    def mouseReleaseEvent(self, event):

        if not self.drawing:
            return

        self.drawing = False
        self.current_point = event.position()

        first = self.widget_to_normalized(self.start_point)
        second = self.widget_to_normalized(self.current_point)

        self.start_point = None
        self.current_point = None

        if first is None or second is None:
            self.update()
            return

        x1, y1 = first
        x2, y2 = second

        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        width = right - left
        height = bottom - top

        # Ignore extremely small boxes
        if width < 0.003 or height < 0.003:
            self.update()
            return

        cx = (left + right) / 2
        cy = (top + bottom) / 2

        self.box_created.emit(
            (cx, cy, width, height)
        )

        self.update()


class AnnotationStudioPage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.images = []
        self.current_index = -1

        self.images_directory = None
        self.labels_directory = None

        self.annotations = []

        self.init_ui()

    def init_ui(self):

        main_layout = QVBoxLayout(self)

        # Header
        title = QLabel("Annotation Studio")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Create, inspect and edit YOLO bounding-box annotations."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Folder controls
        folder_layout = QHBoxLayout()

        self.open_images_button = QPushButton("Open Images Folder")
        self.open_images_button.clicked.connect(
            self.select_images_folder
        )

        self.open_labels_button = QPushButton("Open Labels Folder")
        self.open_labels_button.clicked.connect(
            self.select_labels_folder
        )

        self.folder_status = QLabel("No images folder selected")
        self.folder_status.setObjectName("panelText")
        self.folder_status.setWordWrap(True)

        folder_layout.addWidget(self.open_images_button)
        folder_layout.addWidget(self.open_labels_button)
        folder_layout.addWidget(self.folder_status, 1)

        main_layout.addLayout(folder_layout)

        # Main workspace
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Image navigation panel
        image_panel = QWidget()
        image_layout = QVBoxLayout(image_panel)

        image_layout.addWidget(QLabel("Images"))

        self.image_list = QListWidget()
        self.image_list.currentRowChanged.connect(
            self.load_selected_image
        )

        image_layout.addWidget(self.image_list)

        splitter.addWidget(image_panel)

        # Annotation canvas
        canvas_panel = QWidget()
        canvas_layout = QVBoxLayout(canvas_panel)

        self.canvas = AnnotationCanvas()
        self.canvas.box_created.connect(
            self.add_annotation
        )

        canvas_layout.addWidget(self.canvas, 1)

        # Class selection
        class_layout = QHBoxLayout()

        class_layout.addWidget(QLabel("Defect Class"))

        self.class_selector = QComboBox()

        for class_id, class_name in CLASS_NAMES.items():
            self.class_selector.addItem(
                f"{class_id} - {class_name}",
                class_id
            )

        class_layout.addWidget(self.class_selector)
        class_layout.addStretch()

        canvas_layout.addLayout(class_layout)

        splitter.addWidget(canvas_panel)

        # Annotation list panel
        annotation_panel = QWidget()
        annotation_layout = QVBoxLayout(annotation_panel)

        annotation_layout.addWidget(QLabel("Annotations"))

        self.annotation_list = QListWidget()
        annotation_layout.addWidget(self.annotation_list)

        self.delete_button = QPushButton("Delete Selected Box")
        self.delete_button.clicked.connect(
            self.delete_annotation
        )

        self.save_button = QPushButton("Save YOLO Annotations")
        self.save_button.clicked.connect(
            self.save_annotations
        )

        annotation_layout.addWidget(self.delete_button)
        annotation_layout.addWidget(self.save_button)

        splitter.addWidget(annotation_panel)

        splitter.setSizes([180, 650, 230])

        main_layout.addWidget(splitter, 1)

        # Bottom navigation
        navigation_layout = QHBoxLayout()

        self.previous_button = QPushButton("Previous Image")
        self.previous_button.clicked.connect(
            self.previous_image
        )

        self.next_button = QPushButton("Next Image")
        self.next_button.clicked.connect(
            self.next_image
        )

        self.image_counter = QLabel("0 / 0")
        self.image_counter.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        navigation_layout.addWidget(self.previous_button)
        navigation_layout.addWidget(self.image_counter, 1)
        navigation_layout.addWidget(self.next_button)

        main_layout.addLayout(navigation_layout)

    def select_images_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Images Folder"
        )

        if not folder:
            return

        self.images_directory = Path(folder)

        self.images = sorted(
            path for path in self.images_directory.rglob("*")
            if path.is_file()
            and path.suffix.lower() in IMAGE_EXTENSIONS
        )

        self.image_list.clear()

        for image_path in self.images:
            self.image_list.addItem(
                str(image_path.relative_to(self.images_directory))
            )

        self.folder_status.setText(
            f"Images: {self.images_directory}"
        )

        if self.images:
            self.image_list.setCurrentRow(0)
        else:
            self.current_index = -1
            self.canvas.set_image("")
            self.canvas.set_annotations([])
            self.image_counter.setText("0 / 0")
            QMessageBox.information(
                self,
                "No Images",
                "No supported images were found in this folder."
            )

    def select_labels_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select YOLO Labels Folder"
        )

        if not folder:
            return

        self.labels_directory = Path(folder)

        self.folder_status.setText(
            f"Images: {self.images_directory or 'Not selected'}\n"
            f"Labels: {self.labels_directory}"
        )

        if self.current_index >= 0:
            self.load_selected_image(self.current_index)

    def load_selected_image(self, index):

        if index < 0 or index >= len(self.images):
            return

        self.current_index = index

        image_path = self.images[index]

        self.canvas.set_image(image_path)

        self.annotations = []

        if self.labels_directory:

            relative_path = image_path.relative_to(
                self.images_directory
            )

            label_path = (
                self.labels_directory / relative_path
            ).with_suffix(".txt")

            if label_path.is_file():
                self.annotations = self.read_yolo_labels(
                    label_path
                )

        self.refresh_annotation_list()

        self.canvas.set_annotations(self.annotations)

        self.image_counter.setText(
            f"{index + 1} / {len(self.images)}"
        )

    def read_yolo_labels(self, label_path):

        annotations = []

        try:
            lines = label_path.read_text(
                encoding="utf-8"
            ).splitlines()

            for line in lines:

                parts = line.strip().split()

                if len(parts) != 5:
                    continue

                try:
                    class_id = int(parts[0])
                    cx, cy, width, height = map(float, parts[1:])

                except ValueError:
                    continue

                if (
                    class_id not in CLASS_NAMES
                    or not all(
                        0 <= value <= 1
                        for value in (cx, cy, width, height)
                    )
                    or width <= 0
                    or height <= 0
                    or cx - width / 2 < 0
                    or cy - height / 2 < 0
                    or cx + width / 2 > 1
                    or cy + height / 2 > 1
                ):
                    continue

                annotations.append(
                    (class_id, cx, cy, width, height)
                )

        except OSError:
            return []

        return annotations

    def add_annotation(self, box):

        class_id = self.class_selector.currentData()

        cx, cy, width, height = box

        self.annotations.append(
            (class_id, cx, cy, width, height)
        )

        self.refresh_annotation_list()
        self.canvas.set_annotations(self.annotations)

    def refresh_annotation_list(self):

        self.annotation_list.clear()

        for index, annotation in enumerate(self.annotations):

            class_id, cx, cy, width, height = annotation

            class_name = CLASS_NAMES.get(
                class_id, f"Class {class_id}"
            )

            self.annotation_list.addItem(
                f"{index + 1}. {class_name} | "
                f"W: {width:.3f} H: {height:.3f}"
            )

    def delete_annotation(self):

        selected_row = self.annotation_list.currentRow()

        if selected_row < 0:
            return

        self.annotations.pop(selected_row)

        self.refresh_annotation_list()
        self.canvas.set_annotations(self.annotations)

    def save_annotations(self):

        if self.current_index < 0 or not self.images:
            QMessageBox.warning(
                self,
                "No Image",
                "Select an image before saving annotations."
            )
            return

        if self.labels_directory is None:

            folder = QFileDialog.getExistingDirectory(
                self,
                "Select Labels Output Folder"
            )

            if not folder:
                return

            self.labels_directory = Path(folder)

        image_path = self.images[self.current_index]

        relative_path = image_path.relative_to(
            self.images_directory
        )

        label_path = (
            self.labels_directory / relative_path
        ).with_suffix(".txt")

        label_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        lines = []

        for annotation in self.annotations:

            class_id, cx, cy, width, height = annotation

            lines.append(
                f"{class_id} "
                f"{cx:.6f} "
                f"{cy:.6f} "
                f"{width:.6f} "
                f"{height:.6f}"
            )

        try:
            label_path.write_text(
                "\n".join(lines) + ("\n" if lines else ""),
                encoding="utf-8"
            )

        except OSError as error:
            QMessageBox.critical(
                self,
                "Save Failed",
                str(error)
            )
            return

        QMessageBox.information(
            self,
            "Saved",
            f"Annotations saved to:\n{label_path}"
        )

    def previous_image(self):

        if self.current_index > 0:
            self.image_list.setCurrentRow(
                self.current_index - 1
            )

    def next_image(self):

        if self.current_index < len(self.images) - 1:
            self.image_list.setCurrentRow(
                self.current_index + 1
            )
