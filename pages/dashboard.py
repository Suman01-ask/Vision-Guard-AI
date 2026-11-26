
try:
    from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
except ImportError as exc:
    raise ImportError(
        "DashboardPage requires PySide6. Install it in the active environment "
        "with: python -m pip install PySide6"
    ) from exc


class DashboardPage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.init_ui()

    def init_ui(self):
        # Main dashboard layout
        self.layout = QVBoxLayout(self)

        # Dashboard heading
        self.title_label = QLabel("VisionGuard Overview")

        self.layout.addWidget(self.title_label)


from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QGridLayout,
)
from PySide6.QtCore import Qt


class DashboardPage(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Dashboard header
        header_layout = QVBoxLayout()

        title = QLabel("VisionGuard Overview")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Steel Surface Defect Inspection | Dataset & Model Analytics"
        )
        subtitle.setObjectName("pageSubtitle")

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        main_layout.addLayout(header_layout)

        # KPI cards
        kpi_layout = QGridLayout()
        kpi_layout.setSpacing(16)

        self.total_images_card = self.create_card("1,799", "Total Images")
        self.defect_classes_card = self.create_card("6", "Defect Classes")
        self.model_card = self.create_card("YOLO11n", "Detection Model")
        self.hardware_card = self.create_card("CPU", "Training Hardware")

        kpi_layout.addWidget(self.total_images_card, 0, 0)
        kpi_layout.addWidget(self.defect_classes_card, 0, 1)
        kpi_layout.addWidget(self.model_card, 0, 2)
        kpi_layout.addWidget(self.hardware_card, 0, 3)

        main_layout.addLayout(kpi_layout)

        # Main content section
        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        # Dataset overview panel
        dataset_panel = QFrame()
        dataset_panel.setObjectName("dashboardPanel")

        dataset_layout = QVBoxLayout(dataset_panel)

        dataset_title = QLabel("Dataset Overview")
        dataset_title.setObjectName("sectionTitle")

        dataset_description = QLabel(
            "Steel surface defect dataset\n\n"
            "• Total images: 1,799\n"
            "• Number of classes: 6\n"
            "• Train / Validation / Test: Available\n\n"
            "Classes:\n"
            "1. Crazing\n"
            "2. Inclusion\n"
            "3. Patches\n"
            "4. Pitted Surface\n"
            "5. Rolled-in Scale\n"
            "6. Scratches"
        )
        dataset_description.setObjectName("panelText")

        dataset_layout.addWidget(dataset_title)
        dataset_layout.addWidget(dataset_description)
        dataset_layout.addStretch()

        # Model status panel
        model_panel = QFrame()
        model_panel.setObjectName("dashboardPanel")

        model_layout = QVBoxLayout(model_panel)

        model_title = QLabel("Model Status")
        model_title.setObjectName("sectionTitle")

        model_description = QLabel(
            "Current model: YOLO11n\n\n"
            "Inference hardware: CPU\n"
            "Framework: Ultralytics\n\n"
            "Focus areas:\n"
            "• Crazing detection\n"
            "• Rolled-in scale detection\n"
            "• False negative analysis\n"
            "• Human review workflow"
        )
        model_description.setObjectName("panelText")

        model_layout.addWidget(model_title)
        model_layout.addWidget(model_description)
        model_layout.addStretch()

        content_layout.addWidget(dataset_panel, 1)
        content_layout.addWidget(model_panel, 1)

        main_layout.addLayout(content_layout)
        main_layout.addStretch()

    def create_card(self, value, description):
        card = QFrame()
        card.setObjectName("kpiCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 18, 16, 18)

        value_label = QLabel(value)
        value_label.setObjectName("kpiValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        description_label = QLabel(description)
        description_label.setObjectName("kpiDescription")

        layout.addWidget(value_label)
        layout.addWidget(description_label)

        return card
