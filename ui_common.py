"""Theme and small widgets shared by the FLUENTPACE windows."""
import os
import tempfile

from PyQt5 import QtCore, QtGui, QtWidgets


APP_STYLESHEET = """
QWidget {
    color: #1f2933;
}
QMainWindow, QDialog {
    background: #f3f5f9;
}
QFrame#sidePanel {
    background: #ffffff;
    border: 1px solid #d5dce6;
    border-radius: 8px;
}
QLabel#sectionTitle {
    color: #1f5fa8;
    font-size: 11pt;
    font-weight: bold;
    padding-top: 6px;
}
QLabel#fieldLabel {
    color: #5b6776;
    font-weight: bold;
}
QLabel#placeholder {
    color: #8a96a6;
    font-size: 11pt;
    background: #ffffff;
    border: 1px dashed #c3ccd8;
    border-radius: 8px;
}
QLabel#infoBox {
    background: #eef4fb;
    border: 1px solid #b9cde6;
    border-radius: 6px;
    padding: 8px;
}
QLabel#statusBox {
    background: #ffffff;
    border: 1px solid #d5dce6;
    border-radius: 6px;
    padding: 6px;
}
QLabel#noteOk {
    background: #e3f3e6;
    border: 1px solid #9fd3a9;
    border-radius: 6px;
    padding: 6px;
}
QLabel#noteWarn {
    background: #fff4d6;
    border: 1px solid #ebc96b;
    border-radius: 6px;
    padding: 6px;
}
QLabel#resultText {
    background: #ffffff;
    border: 1px solid #d5dce6;
    border-radius: 6px;
    padding: 10px;
}
QPushButton {
    background: #ffffff;
    border: 1px solid #b8c3d1;
    border-radius: 5px;
    padding: 6px 16px;
}
QPushButton:hover {
    background: #eef3fa;
    border-color: #1f5fa8;
}
QPushButton:pressed {
    background: #dde7f4;
}
QPushButton:disabled {
    color: #9aa5b3;
    background: #f1f3f6;
    border-color: #d5dce6;
}
QPushButton#primaryButton {
    background: #1f5fa8;
    border-color: #1f5fa8;
    color: #ffffff;
    font-weight: bold;
}
QPushButton#primaryButton:hover {
    background: #184c87;
}
QPushButton#primaryButton:pressed {
    background: #143f70;
}
QPushButton#primaryButton:disabled {
    background: #9db5d3;
    border-color: #9db5d3;
}
QLineEdit, QComboBox {
    background: #ffffff;
    border: 1px solid #b8c3d1;
    border-radius: 4px;
    padding: 3px 6px;
}
QLineEdit:focus, QComboBox:focus {
    border-color: #1f5fa8;
}
QLineEdit:disabled, QComboBox:disabled {
    background: #f1f3f6;
    color: #7b8794;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 24px;
    border: none;
}
QComboBox::down-arrow {
    image: url(%ARROW%);
    width: 10px;
    height: 6px;
}
QComboBox::down-arrow:disabled {
    image: url(%ARROW_DISABLED%);
}
QComboBox QAbstractItemView {
    background: #ffffff;
    selection-background-color: #1f5fa8;
    selection-color: #ffffff;
}
QCheckBox {
    spacing: 8px;
    padding: 2px 0;
}
QTableWidget {
    background: #ffffff;
    alternate-background-color: #f6f8fb;
    border: 1px solid #d5dce6;
    border-radius: 6px;
    gridline-color: #e1e6ee;
    selection-background-color: #cfe0f5;
    selection-color: #1f2933;
}
QHeaderView::section {
    background: #e7eef8;
    color: #1f3864;
    font-weight: bold;
    border: none;
    border-right: 1px solid #d5dce6;
    border-bottom: 1px solid #d5dce6;
    padding: 5px;
}
QScrollArea {
    border: none;
    background: transparent;
}
QScrollArea > QWidget > QWidget {
    background: transparent;
}
QSplitter::handle {
    background: #d5dce6;
}
QScrollBar:vertical {
    background: transparent;
    width: 12px;
    margin: 0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 12px;
    margin: 0;
}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: #c3ccd8;
    border-radius: 5px;
    min-height: 30px;
    min-width: 30px;
}
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {
    background: #9aa8ba;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QStatusBar {
    background: #e9edf3;
}
"""


def arrowImage(color, fileName):
    """Small down arrow for the combo boxes, written to the temporary folder."""
    pixmap = QtGui.QPixmap(20, 12)
    pixmap.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.Antialiasing)
    painter.setPen(QtCore.Qt.NoPen)
    painter.setBrush(QtGui.QColor(color))
    painter.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(1, 1), QtCore.QPointF(19, 1), QtCore.QPointF(10, 11)]))
    painter.end()
    path = os.path.join(tempfile.gettempdir(), fileName)
    pixmap.save(path, "PNG")
    return path.replace("\\", "/")


def applyTheme(app):
    app.setStyle("Fusion")
    font = QtGui.QFont("Segoe UI", 10)
    font.setStyleHint(QtGui.QFont.SansSerif)
    app.setFont(font)
    palette = app.palette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor("#f3f5f9"))
    palette.setColor(QtGui.QPalette.Base, QtGui.QColor("#ffffff"))
    palette.setColor(QtGui.QPalette.Highlight, QtGui.QColor("#1f5fa8"))
    palette.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor("#ffffff"))
    app.setPalette(palette)
    styleSheet = APP_STYLESHEET.replace("%ARROW%", arrowImage("#5b6776", "fluentpace_arrow.png"))
    styleSheet = styleSheet.replace("%ARROW_DISABLED%", arrowImage("#b8c3d1", "fluentpace_arrow_disabled.png"))
    app.setStyleSheet(styleSheet)


def configureHighDpi():
    """Scale the interface with the Windows display setting (125 %, 150 %, ...).

    Must be called before the QApplication is created.
    """
    if hasattr(QtGui.QGuiApplication, "setHighDpiScaleFactorRoundingPolicy"):
        QtGui.QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
            QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)


def fitToScreen(window, width, height, ratio=0.92):
    """Resize the window to (width, height), but at least to what its contents need
    and at most to `ratio` of the available screen, and centre it.

    Returns False if the contents do not fit on the screen.
    """
    window.ensurePolished()
    needed = window.minimumSizeHint()
    width = max(width, needed.width())
    height = max(height, needed.height())
    screen = QtWidgets.QApplication.primaryScreen()
    if screen is None:
        window.resize(width, height)
        return True
    area = screen.availableGeometry()
    w = min(width, int(area.width() * ratio))
    h = min(height, int(area.height() * ratio))
    window.resize(w, h)
    window.move(area.x() + (area.width() - w) // 2, area.y() + (area.height() - h) // 2)
    return w == width and h == height


def showFitted(window):
    """Show the window, maximized when its contents do not fit on the screen."""
    if getattr(window, "startMaximized", False):
        window.showMaximized()
    else:
        window.show()


class ImageView(QtWidgets.QWidget):
    """Shows an image scaled to the available space with its aspect ratio kept."""

    def __init__(self, parent=None, minimumHeight=120, followWidth=False):
        """followWidth=True lets the height follow the width (for use inside a scroll area)."""
        super().__init__(parent)
        self._pixmap = QtGui.QPixmap()
        self._scaled = QtGui.QPixmap()
        self._followWidth = followWidth
        self.setMinimumSize(160, minimumHeight)
        policy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        policy.setHeightForWidth(followWidth)
        self.setSizePolicy(policy)

    def setImage(self, path):
        self._pixmap = QtGui.QPixmap(path)
        self._scaled = QtGui.QPixmap()
        self.updateGeometry()
        self.update()
        return not self._pixmap.isNull()

    def clear(self):
        self._pixmap = QtGui.QPixmap()
        self._scaled = QtGui.QPixmap()
        self.update()

    def hasImage(self):
        return not self._pixmap.isNull()

    def hasHeightForWidth(self):
        return self._followWidth and not self._pixmap.isNull()

    def heightForWidth(self, width):
        if self._pixmap.isNull():
            return self.minimumHeight()
        return max(self.minimumHeight(), int(width * self._pixmap.height() / self._pixmap.width()))

    def sizeHint(self):
        if self._pixmap.isNull():
            return QtCore.QSize(400, 260)
        return QtCore.QSize(600, self.heightForWidth(600))

    def paintEvent(self, event):
        if self._pixmap.isNull():
            return
        target = self._pixmap.size().scaled(self.size(), QtCore.Qt.KeepAspectRatio)
        if self._scaled.size() != target:
            self._scaled = self._pixmap.scaled(target, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        painter = QtGui.QPainter(self)
        x = (self.width() - self._scaled.width()) // 2
        y = (self.height() - self._scaled.height()) // 2
        painter.drawPixmap(x, y, self._scaled)
