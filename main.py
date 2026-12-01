from pages.image_explorer import ImageExplorerPage
from pages.dataset_manager import DatasetManagerPage
from pages.annotation_studio import AnnotationStudioPage
from pages.dataset_quality_audit import DatasetQualityAuditPage
from pages.detection_mode import DetectionMode
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QStackedWidget,
)

from pages.dashboard import DashboardPage


class VisionGuardStudio(QMainWindow):

    def __init__(self, dashboard, image_explorer, dataset_manager, annotation_studio, dataset_quality_audit):
        super().__init__()

        # 1. Window configuration
        self.setWindowTitle("VisionGuard Studio")
        self.resize(1200, 800)

        # 2. Store page objects
        self.dashboard = dashboard
        self.image_explorer = image_explorer
        self.dataset_manager = dataset_manager
        self.annotation_studio = annotation_studio
        self.dataset_quality_audit = dataset_quality_audit
        self.detection_mode = detection_mode

        # 3. Main layout
        main_layout = QHBoxLayout()

        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # 4. Sidebar
        self.sidebar_layout = QVBoxLayout()

        self.sidebar = QWidget()
        self.sidebar.setLayout(self.sidebar_layout)
        self.sidebar.setFixedWidth(200)

        self.sidebar_layout.setSpacing(8)
        self.sidebar_layout.setContentsMargins(12, 12, 12, 12)

        main_layout.addWidget(self.sidebar)

        # 5. Navigation buttons
        self.dashboard_button = QPushButton("Dashboard")
        self.dashboard_button.clicked.connect(self.show_dashboard)
        self.sidebar_layout.addWidget(self.dashboard_button)

        self.image_explorer_button = QPushButton("Image Explorer")
        self.image_explorer_button.clicked.connect(self.show_image_explorer)
        self.sidebar_layout.addWidget(self.image_explorer_button)

        self.dataset_manager_button = QPushButton("Dataset Manager")
        self.dataset_manager_button.clicked.connect(self.show_dataset_manager)
        self.sidebar_layout.addWidget(self.dataset_manager_button)

        self.annotation_studio_button = QPushButton("Annotaion Studio")
        self.annotation_studio_button.clicked.connect(self.show_annotation_studio)
        self.sidebar_layout.addWidget(self.annotation_studio_button)

        self.quality_audit_button = QPushButton("Dataset Quality Audit")
        self.quality_audit_button.clicked.connect(self.show_dataset_quality_audit)
        self.sidebar_layout.addWidget(self.quality_audit_button)

        self.detection_button.clicked.connect(
        lambda: self.stack.setCurrentWidget(
        self.detection_page))
        self.sidebar_layout.addStretch()

        # 6. Workspace
        self.workspace = QStackedWidget()

        self.workspace.addWidget(self.dashboard)
        self.workspace.addWidget(self.image_explorer)
        self.workspace.addWidget(self.dataset_manager)
        self.workspace.addWidget(self.annotation_studio)
        self.workspace.addWidget(self.dataset_quality_audit)
        self.workspace.addWidget(self.detection_mode.py)

        main_layout.addWidget(self.workspace, 1)

        # 7. Default page
        # self.workspace.setCurrentWidget(self.dashboard)

    # 8. Navigation methods

    def show_dashboard(self):
        self.workspace.setCurrentWidget(self.dashboard)

    def show_image_explorer(self):
        self.workspace.setCurrentWidget(self.image_explorer)

    def show_dataset_manager(self):
        self.workspace.setCurrentWidget(self.dataset_manager)

    def show_annotation_studio(self):
        self.workspace.setCurrentWigdet(self.annotation_studio)

    def show_dataset_quality_audit(self):
        self.workspace.setCurrentWidget(self.dataset_quality_audit)


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================


if __name__ == "__main__":

    app = QApplication(sys.argv)

    # Load application stylesheet
    with open("styles.qss", "r") as file:
        app.setStyleSheet(file.read())

    # Create page objects
    dashboard = DashboardPage()
    image_explorer = ImageExplorerPage()

    dataset_manager = DatasetManagerPage()
    annotation_studio = AnnotationStudioPage()

    dataset_quality_audit = DatasetQualityAuditPage()

    # Create main application window
    window = VisionGuardStudio(
        dashboard,
        image_explorer,
        dataset_manager,
        annotation_studio,
        dataset_quality_audit
    )

    window.show()

    sys.exit(app.exec())
