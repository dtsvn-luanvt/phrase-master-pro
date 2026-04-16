import sys
from pathlib import Path

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from .data_loader import DataLoader
from .ui import MainWindow


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def bundle_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", project_root()))
    return project_root()


def resource_path(*parts: str) -> Path:
    external_path = project_root().joinpath(*parts)
    if external_path.exists():
        return external_path
    return bundle_root().joinpath(*parts)


def load_stylesheet() -> str:
    style_path = resource_path("src", "styles.qss")
    if style_path.exists():
        with style_path.open("r", encoding="utf-8") as file_handle:
            return file_handle.read()
    return ""


def main() -> None:
    runtime_root = project_root()
    runtime_data_dir = runtime_root / "data"
    packaged_data_dir = resource_path("data")
    data_dir = runtime_data_dir if runtime_data_dir.exists() else packaged_data_dir
    if not data_dir.exists():
        data_dir.mkdir(parents=True, exist_ok=True)

    progress_file = runtime_root / "progress.json"
    progress_file.parent.mkdir(parents=True, exist_ok=True)

    loader = DataLoader(str(data_dir), str(progress_file))
    library = loader.load_all()

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    icon_path = resource_path("src", "icon.svg")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    style = load_stylesheet()
    if style:
        app.setStyleSheet(style)

    window = MainWindow(library)
    window.show()

    exit_code = app.exec()
    loader.save_progress(library)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
