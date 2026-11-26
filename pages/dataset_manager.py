
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QGroupBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QProgressBar,
)


class DatasetManagerPage(QWidget):

    # YOLO class IDs mapped to defect names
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

    def __init__(self, parent=None):
        super().__init__(parent)

        self.dataset_root = None
        self.dataset_stats = {}

        self.init_ui()

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)

        # Header
        title = QLabel("Dataset Manager")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Inspect dataset structure, annotations and class distribution."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Dataset selection
        selection_layout = QHBoxLayout()

        self.path_label = QLabel("No dataset selected")
        self.path_label.setObjectName("panelText")
        self.path_label.setWordWrap(True)

        self.select_button = QPushButton("Select Dataset Folder")
        self.select_button.clicked.connect(self.select_dataset)

        self.refresh_button = QPushButton("Refresh Analysis")
        self.refresh_button.clicked.connect(self.analyze_dataset)
        self.refresh_button.setEnabled(False)

        selection_layout.addWidget(self.path_label, 1)
        selection_layout.addWidget(self.select_button)
        selection_layout.addWidget(self.refresh_button)

        main_layout.addLayout(selection_layout)

        # KPI cards
        kpi_layout = QGridLayout()
        kpi_layout.setSpacing(12)

        self.total_images_value = self.create_kpi_card(
            kpi_layout, 0, 0, "Total Images"
        )

        self.total_labels_value = self.create_kpi_card(
            kpi_layout, 0, 1, "Annotation Files"
        )

        self.missing_labels_value = self.create_kpi_card(
            kpi_layout, 0, 2, "Missing Labels"
        )

        self.empty_labels_value = self.create_kpi_card(
            kpi_layout, 0, 3, "Empty Labels"
        )

        main_layout.addLayout(kpi_layout)

        # Split overview
        split_group = QGroupBox("Dataset Split Overview")
        split_layout = QVBoxLayout(split_group)

        self.split_table = QTableWidget(0, 4)
        self.split_table.setHorizontalHeaderLabels([
            "Split",
            "Images",
            "Annotations",
            "Status",
        ])

        self.configure_table(self.split_table)
        split_layout.addWidget(self.split_table)

        main_layout.addWidget(split_group)

        # Class distribution
        class_group = QGroupBox("Defect Class Distribution")
        class_layout = QVBoxLayout(class_group)

        self.class_table = QTableWidget(0, 3)
        self.class_table.setHorizontalHeaderLabels([
            "Class ID",
            "Defect Class",
            "Annotated Objects",
        ])

        self.configure_table(self.class_table)
        class_layout.addWidget(self.class_table)

        main_layout.addWidget(class_group, 1)

        # Analysis status
        self.status_label = QLabel(
            "Select a YOLO dataset folder to begin analysis."
        )
        self.status_label.setObjectName("panelText")

        main_layout.addWidget(self.status_label)

    def create_kpi_card(self, grid, row, column, heading):

        card = QGroupBox(heading)
        card_layout = QVBoxLayout(card)

        value_label = QLabel("—")
        value_label.setObjectName("kpiValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card_layout.addWidget(value_label)

        grid.addWidget(card, row, column)

        return value_label

    def configure_table(self, table):

        table.setAlternatingRowColors(True)
        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.verticalHeader().setVisible(False)

    def select_dataset(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select YOLO Dataset Root Folder"
        )

        if not folder:
            return

        self.dataset_root = Path(folder)
        self.path_label.setText(str(self.dataset_root))
        self.refresh_button.setEnabled(True)

        self.analyze_dataset()

    def find_split_directories(self, split):

        root = self.dataset_root

        # Supported structure A:
        # dataset/train/images
        # dataset/train/labels
        images_dir = root / split / "images"
        labels_dir = root / split / "labels"

        if images_dir.is_dir():
            return images_dir, labels_dir

        # Supported structure B:
        # dataset/images/train
        # dataset/labels/train
        images_dir = root / "images" / split
        labels_dir = root / "labels" / split

        if images_dir.is_dir():
            return images_dir, labels_dir

        return None, None

    def get_image_files(self, images_dir):

        if not images_dir:
            return []

        return sorted(
            path for path in images_dir.rglob("*")
            if path.is_file()
            and path.suffix.lower() in self.IMAGE_EXTENSIONS
        )

    def analyze_dataset(self):

        if not self.dataset_root or not self.dataset_root.is_dir():
            return

        total_images = 0
        total_labels = 0
        missing_labels = 0
        empty_labels = 0

        class_counts = {
            class_id: 0
            for class_id in self.CLASS_NAMES
        }

        split_results = []

        for split in self.SPLITS:

            images_dir, labels_dir = self.find_split_directories(split)

            image_files = self.get_image_files(images_dir)

            split_label_count = 0
            split_missing_count = 0

            for image_path in image_files:

                # Corresponding YOLO annotation file
                relative_path = image_path.relative_to(images_dir)
                label_path = (
                    labels_dir / relative_path
                ).with_suffix(".txt") if labels_dir else None

                if not label_path or not label_path.is_file():
                    missing_labels += 1
                    split_missing_count += 1
                    continue

                total_labels += 1
                split_label_count += 1

                try:
                    content = label_path.read_text(
                        encoding="utf-8"
                    ).strip()

                except OSError:
                    continue

                if not content:
                    empty_labels += 1
                    continue

                for line in content.splitlines():

                    parts = line.strip().split()

                    if not parts:
                        continue

                    try:
                        class_id = int(float(parts[0]))
                    except ValueError:
                        continue

                    if class_id in class_counts:
                        class_counts[class_id] += 1

            total_images += len(image_files)

            split_results.append({
                "name": split,
                "images": len(image_files),
                "labels": split_label_count,
                "missing": split_missing_count,
            })

        self.dataset_stats = {
            "total_images": total_images,
            "total_labels": total_labels,
            "missing_labels": missing_labels,
            "empty_labels": empty_labels,
            "class_counts": class_counts,
            "splits": split_results,
        }

        self.update_dashboard()

    def update_dashboard(self):

        stats = self.dataset_stats

        self.total_images_value.setText(
            str(stats["total_images"])
        )

        self.total_labels_value.setText(
            str(stats["total_labels"])
        )

        self.missing_labels_value.setText(
            str(stats["missing_labels"])
        )

        self.empty_labels_value.setText(
            str(stats["empty_labels"])
        )

        # Update split table
        self.split_table.setRowCount(0)

        for result in stats["splits"]:

            row = self.split_table.rowCount()
            self.split_table.insertRow(row)

            status = (
                "Available"
                if result["images"] > 0
                else "Not found"
            )

            values = [
                result["name"],
                result["images"],
                result["labels"],
                status,
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.split_table.setItem(row, column, item)

        # Update class table
        self.class_table.setRowCount(0)

        for class_id, class_name in self.CLASS_NAMES.items():

            row = self.class_table.rowCount()
            self.class_table.insertRow(row)

            values = [
                class_id,
                class_name,
                stats["class_counts"][class_id],
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.class_table.setItem(row, column, item)

        self.status_label.setText(
            f"Analysis complete | "
            f"{stats['total_images']} images | "
            f"{stats['missing_labels']} missing labels | "
            f"{stats['empty_labels']} empty labels"
        )
