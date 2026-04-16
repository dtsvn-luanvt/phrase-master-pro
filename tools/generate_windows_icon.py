from io import BytesIO
from pathlib import Path

from PIL import Image
from PyQt6.QtCore import QByteArray, QBuffer, QIODevice, QRectF
from PyQt6.QtGui import QGuiApplication, QImage, QPainter
from PyQt6.QtSvg import QSvgRenderer


ICON_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def render_svg_to_ico(svg_path: Path, ico_path: Path, size: int = 256) -> None:
    app = QGuiApplication.instance() or QGuiApplication([])

    renderer = QSvgRenderer(str(svg_path))
    if not renderer.isValid():
        raise RuntimeError(f"Unable to render SVG icon: {svg_path}")

    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(0)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()

    byte_array = QByteArray()
    buffer = QBuffer(byte_array)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    buffer.close()

    pil_image = Image.open(BytesIO(bytes(byte_array)))
    pil_image.save(ico_path, format="ICO", sizes=ICON_SIZES)

    if app is not None and QGuiApplication.instance() is app:
        app.quit()


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    svg_path = project_root / "src" / "icon.svg"
    ico_path = project_root / "src" / "icon.ico"
    render_svg_to_ico(svg_path, ico_path)
    print(f"Generated Windows icon: {ico_path}")


if __name__ == "__main__":
    main()
