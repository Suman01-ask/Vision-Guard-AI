
import time
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QSlider, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None


class DetectionMode(QWidget):

    def __init__(self):
        super().__init__()

        self.model = None
        self.image_path = None
        self.init_ui()

    def init_ui(self):

        layout = QVBoxLayout(self)
        layout.setSpacing(18)

        title = QLabel("Detection Mode")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "AI-powered visual defect inspection"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Model section
        model_frame = QFrame()
        model_layout = QHBoxLayout(model_frame)

        self.model_status = QLabel("Model: Not Loaded")
        self.load_model_btn = QPushButton("Load Model")

        self.load_model_btn.clicked.connect(
            self.load_model
        )

        model_layout.addWidget(self.model_status)
        model_layout.addWidget(self.load_model_btn)

        layout.addWidget(model_frame)

        # Image section
        self.image_preview = QLabel("No image selected")
        self.image_preview.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.image_preview.setMinimumSize(500, 300)
        self.image_preview.setFrameShape(
            QFrame.Shape.Box
        )

        self.upload_btn = QPushButton("Upload Image")
        self.upload_btn.clicked.connect(
            self.upload_image
        )

        layout.addWidget(self.upload_btn)
        layout.addWidget(self.image_preview)

        # Confidence threshold
        layout.addWidget(
            QLabel("Confidence Threshold")
        )

        self.confidence_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.confidence_slider.setRange(1, 100)
        self.confidence_slider.setValue(25)

        self.confidence_value = QLabel("0.25")

        self.confidence_slider.valueChanged.connect(
            lambda value: self.confidence_value.setText(
                f"{value / 100:.2f}"
            )
        )

        layout.addWidget(self.confidence_slider)
        layout.addWidget(self.confidence_value)

        # Run detection
        self.detect_btn = QPushButton("Run Detection")
        self.detect_btn.clicked.connect(
            self.run_detection
        )

        layout.addWidget(self.detect_btn)

        # Results
        self.results_label = QLabel(
            "Detection results will appear here"
        )

        layout.addWidget(self.results_label)
        layout.addStretch()

    def load_model(self):

        if YOLO is None:
            QMessageBox.warning(
                self,
                "Inference Dependency Missing",
                "Detection Mode requires Ultralytics. Install the application "
                "requirements, then restart VisionGuard Studio.",
            )
            return

        model_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select YOLO Model",
            "",
            "YOLO Model (*.pt)"
        )

        if not model_path:
            return

        try:
            self.model = YOLO(model_path)
            self.model_status.setText(
                f"Model: {Path(model_path).name}"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Model Loading Error",
                str(error)
            )

    def upload_image(self):

        image_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Inspection Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff)"
        )

        if not image_path:
            return

        self.image_path = image_path

        pixmap = QPixmap(image_path)

        self.image_preview.setPixmap(
            pixmap.scaled(
                self.image_preview.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

        self.results_label.setText(
            "Image loaded. Ready for detection."
        )

    def run_detection(self):

        if self.model is None:
            QMessageBox.warning(
                self,
                "Model Missing",
                "Please load a YOLO model first."
            )
            return

        if self.image_path is None:
            QMessageBox.warning(
                self,
                "Image Missing",
                "Please upload an image first."
            )
            return

        try:
            confidence = (
                self.confidence_slider.value() / 100
            )

            start_time = time.perf_counter()

            results = self.model.predict(
                source=self.image_path,
                conf=confidence,
                verbose=False
            )

            inference_time = (
                time.perf_counter() - start_time
            ) * 1000

            result = results[0]

            detections = []

            for box in result.boxes:
                class_id = int(box.cls[0])
                score = float(box.conf[0])

                class_name = self.model.names[class_id]

                detections.append(
                    f"{class_name}: {score:.2%}"
                )

            # Display annotated image
            annotated_image = result.plot()

            height, width, channels = (
                annotated_image.shape
            )

            from PySide6.QtGui import QImage

            qimage = QImage(
                annotated_image.data,
                width,
                height,
                channels * width,
                QImage.Format.Format_BGR888
            ).copy()

            pixmap = QPixmap.fromImage(qimage)

            self.image_preview.setPixmap(
                pixmap.scaled(
                    self.image_preview.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

            result_text = (
                f"Detected Objects: {len(detections)}\n"
                f"Inference Time: {inference_time:.2f} ms\n\n"
            )

            result_text += (
                "\n".join(detections)
                if detections
                else "No defects detected."
            )

            self.results_label.setText(result_text)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Detection Error",
                str(error)
            )
