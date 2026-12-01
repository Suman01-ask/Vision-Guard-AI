
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImageReader
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QGroupBox,
    QMessageBox,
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

SPLITS = ("train", "valid", "test")


class DatasetQualityAuditPage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.dataset_root = None
        self.findings = []
        self.init_ui()

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(14)

        title = QLabel("Dataset Quality Audit")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Validate image integrity, YOLO annotations and dataset consistency."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Dataset selection
        controls = QHBoxLayout()

        self.path_label = QLabel("No dataset selected")
        self.path_label.setObjectName("panelText")
        self.path_label.setWordWrap(True)

        self.select_button = QPushButton("Select Dataset Folder")
        self.select_button.clicked.connect(self.select_dataset)

        self.audit_button = QPushButton("Run Quality Audit")
        self.audit_button.clicked.connect(self.run_audit)
        self.audit_button.setEnabled(False)

        controls.addWidget(self.path_label, 1)
        controls.addWidget(self.select_button)
        controls.addWidget(self.audit_button)

        main_layout.addLayout(controls)

        # Summary cards
        summary_layout = QHBoxLayout()

        self.issue_value = self.create_summary_card(
            summary_layout, "Total Issues"
        )
        self.error_value = self.create_summary_card(
            summary_layout, "Errors"
        )
        self.warning_value = self.create_summary_card(
            summary_layout, "Warnings"
        )
        self.checked_value = self.create_summary_card(
            summary_layout, "Images Checked"
        )

        main_layout.addLayout(summary_layout)

        # Findings table
        findings_group = QGroupBox("Audit Findings")
        findings_layout = QVBoxLayout(findings_group)

        self.findings_table = QTableWidget(0, 5)
        self.findings_table.setHorizontalHeaderLabels([
            "Severity",
            "Split",
            "File",
            "Issue",
            "Details",
        ])

        self.findings_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.findings_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.findings_table.setAlternatingRowColors(True)
        self.findings_table.verticalHeader().setVisible(False)

        self.findings_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.findings_table.horizontalHeader().setStretchLastSection(True)

        findings_layout.addWidget(self.findings_table)
        main_layout.addWidget(findings_group, 1)

        self.status_label = QLabel(
            "Select a dataset folder to begin."
        )
        self.status_label.setObjectName("panelText")

        main_layout.addWidget(self.status_label)

    def create_summary_card(self, layout, heading):

        card = QGroupBox(heading)
        card_layout = QVBoxLayout(card)

        value = QLabel("—")
        value.setObjectName("kpiValue")
        value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card_layout.addWidget(value)
        layout.addWidget(card)

        return value

    def select_dataset(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select YOLO Dataset Root Folder"
        )

        if not folder:
            return

        self.dataset_root = Path(folder)
        self.path_label.setText(str(self.dataset_root))
        self.audit_button.setEnabled(True)

        self.findings = []
        self.findings_table.setRowCount(0)

        self.issue_value.setText("—")
        self.error_value.setText("—")
        self.warning_value.setText("—")
        self.checked_value.setText("—")

        self.status_label.setText(
            "Dataset selected. Run the audit to inspect it."
        )

    def find_split_directories(self, split):

        root = self.dataset_root

        # Structure A: split/images and split/labels
        images_dir = root / split / "images"
        labels_dir = root / split / "labels"

        if images_dir.is_dir():
            return images_dir, labels_dir

        # Structure B: images/split and labels/split
        images_dir = root / "images" / split
        labels_dir = root / "labels" / split

        if images_dir.is_dir():
            return images_dir, labels_dir

        return None, None

    def add_finding(self, severity, split, file_name, issue, details):

        self.findings.append({
            "severity": severity,
            "split": split,
            "file": str(file_name),
            "issue": issue,
            "details": details,
        })

    def run_audit(self):

        if not self.dataset_root or not self.dataset_root.is_dir():
            return

        self.findings = []
        checked_images = 0
        found_splits = 0

        for split in SPLITS:

            images_dir, labels_dir = self.find_split_directories(split)

            if images_dir is None:
                self.add_finding(
                    "WARNING",
                    split,
                    "-",
                    "Missing split",
                    "Image directory was not found."
                )
                continue

            found_splits += 1

            image_files = [
                path for path in images_dir.rglob("*")
                if path.is_file()
                and path.suffix.lower() in IMAGE_EXTENSIONS
            ]

            label_files = (
                list(labels_dir.rglob("*.txt"))
                if labels_dir and labels_dir.is_dir()
                else []
            )

            matched_labels = set()

            for image_path in image_files:

                checked_images += 1

                relative_path = image_path.relative_to(images_dir)

                # Check image integrity
                reader = QImageReader(str(image_path))

                if not reader.canRead():
                    self.add_finding(
                        "ERROR",
                        split,
                        relative_path,
                        "Unreadable image",
                        reader.errorString()
                    )

                # Find corresponding annotation
                label_path = (
                    labels_dir / relative_path
                ).with_suffix(".txt") if labels_dir else None

                if not label_path or not label_path.is_file():

                    self.add_finding(
                        "ERROR",
                        split,
                        relative_path,
                        "Missing annotation",
                        "No corresponding YOLO label file exists."
                    )
                    continue

                matched_labels.add(label_path.resolve())

                self.validate_label_file(
                    label_path,
                    split,
                    relative_path
                )

            # Find label files without corresponding images
            for label_path in label_files:

                if label_path.resolve() not in matched_labels:

                    self.add_finding(
                        "WARNING",
                        split,
                        label_path.relative_to(labels_dir),
                        "Orphan annotation",
                        "Label file has no corresponding image."
                    )

        self.update_results(checked_images, found_splits)

    def validate_label_file(self, label_path, split, relative_path):

        try:
            content = label_path.read_text(
                encoding="utf-8"
            )

        except (OSError, UnicodeError) as error:

            self.add_finding(
                "ERROR",
                split,
                relative_path,
                "Unreadable annotation",
                str(error)
            )
            return

        lines = [
            line.strip()
            for line in content.splitlines()
            if line.strip()
        ]

        if not lines:

            self.add_finding(
                "WARNING",
                split,
                relative_path,
                "Empty annotation",
                "The label file contains no objects."
            )
            return

        for line_number, line in enumerate(lines, start=1):

            parts = line.split()

            if len(parts) != 5:

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Malformed annotation",
                    f"Line {line_number}: expected 5 values, found {len(parts)}."
                )
                continue

            try:
                class_value = float(parts[0])
                coordinates = [float(value) for value in parts[1:]]

            except ValueError:

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Non-numeric annotation",
                    f"Line {line_number}: contains invalid numeric values."
                )
                continue

            if (
                not class_value.is_integer()
                or int(class_value) not in CLASS_NAMES
            ):

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Invalid class ID",
                    f"Line {line_number}: class ID {parts[0]} is not in 0-5."
                )

            cx, cy, width, height = coordinates

            if not all(
                0 <= value <= 1
                for value in coordinates
            ):

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Coordinate out of range",
                    f"Line {line_number}: YOLO values must be between 0 and 1."
                )
                continue

            if width <= 0 or height <= 0:

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Invalid box dimensions",
                    f"Line {line_number}: width and height must be positive."
                )
                continue

            if (
                cx - width / 2 < 0
                or cy - height / 2 < 0
                or cx + width / 2 > 1
                or cy + height / 2 > 1
            ):

                self.add_finding(
                    "ERROR",
                    split,
                    relative_path,
                    "Bounding box outside image",
                    f"Line {line_number}: box extends beyond image boundaries."
                )

    def update_results(self, checked_images, found_splits):

        errors = sum(
            1 for item in self.findings
            if item["severity"] == "ERROR"
        )

        warnings = sum(
            1 for item in self.findings
            if item["severity"] == "WARNING"
        )

        self.issue_value.setText(str(len(self.findings)))
        self.error_value.setText(str(errors))
        self.warning_value.setText(str(warnings))
        self.checked_value.setText(str(checked_images))

        self.findings_table.setRowCount(0)

        for finding in self.findings:

            row = self.findings_table.rowCount()
            self.findings_table.insertRow(row)

            values = [
                finding["severity"],
                finding["split"],
                finding["file"],
                finding["issue"],
                finding["details"],
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))

                self.findings_table.setItem(
                    row,
                    column,
                    item
                )

        if not self.findings:

            self.status_label.setText(
                f"Audit complete. No issues found. "
                f"{checked_images} images checked across "
                f"{found_splits} detected splits."
            )

        else:

            self.status_label.setText(
                f"Audit complete | {checked_images} images checked | "
                f"{errors} errors | {warnings} warnings."
            )

        if found_splits == 0:
            QMessageBox.warning(
                self,
                "Dataset Structure Not Found",
                "No supported train, valid or test image folders were found."
            )
            