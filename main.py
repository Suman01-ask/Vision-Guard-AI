import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from pages.annotation_studio import AnnotationStudioPage
from pages.dashboard import DashboardPage
from pages.dataset_manager import DatasetManagerPage
from pages.dataset_quality_audit import DatasetQualityAuditPage
from pages.detection_mode import DetectionMode
from pages.image_explorer import ImageExplorerPage


class VisionGuardStudio(QMainWindow):
    """Main window that owns and navigates VisionGuard Studio pages."""

    def __init__(
        self,
        dashboard,
        image_explorer,
        dataset_manager,
        annotation_studio,
        dataset_quality_audit,
        detection_mode,
    ):
        super().__init__()
        self.setWindowTitle("VisionGuard Studio")
        self.resize(1200, 800)
        self.dashboard = dashboard
        self.image_explorer = image_explorer
        self.dataset_manager = dataset_manager
        self.annotation_studio = annotation_studio
        self.dataset_quality_audit = dataset_quality_audit
        self.detection_mode = detection_mode

        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        self.setCentralWidget(central_widget)

        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setSpacing(8)
        sidebar_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.addWidget(sidebar)

        self.workspace = QStackedWidget()
        for page in (
            self.dashboard,
            self.image_explorer,
            self.dataset_manager,
            self.annotation_studio,
            self.dataset_quality_audit,
            self.detection_mode,
        ):
            self.workspace.addWidget(page)
        main_layout.addWidget(self.workspace, 1)

        navigation = (
            ("Dashboard", self.dashboard),
            ("Image Explorer", self.image_explorer),
            ("Dataset Manager", self.dataset_manager),
            ("Annotation Studio", self.annotation_studio),
            ("Dataset Quality Audit", self.dataset_quality_audit),
            ("Detection Mode", self.detection_mode),
        )
        for label, page in navigation:
            button = QPushButton(label)
            button.clicked.connect(
                lambda _checked=False, target=page: self.workspace.setCurrentWidget(target)
            )
            sidebar_layout.addWidget(button)
        sidebar_layout.addStretch()
        self.workspace.setCurrentWidget(self.dashboard)


def main():
    app = QApplication(sys.argv)
    stylesheet = Path(__file__).with_name("styles.qss")
    app.setStyleSheet(stylesheet.read_text(encoding="utf-8"))
    window = VisionGuardStudio(
        DashboardPage(),
        ImageExplorerPage(),
        DatasetManagerPage(),
        AnnotationStudioPage(),
        DatasetQualityAuditPage(),
        DetectionMode(),
    )
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
