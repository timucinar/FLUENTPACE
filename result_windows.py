"""Result windows of the control charts."""
import os

from PyQt5 import QtCore, QtGui, QtWidgets

from ui_common import ImageView, fitToScreen


class ResultWindowUi(object):
    """Result window with the chart images on top and the result text below.

    Subclasses set the window title, the chart files and the number of columns.
    """

    title = "Results"
    plotFiles = ()
    columns = 3
    initialSize = (1500, 900)

    def setupUi(self, ResultWindow):
        self.window = ResultWindow
        ResultWindow.setObjectName("ResultWindow")
        ResultWindow.setWindowTitle(self.title)
        fitToScreen(ResultWindow, *self.initialSize)

        self.centralwidget = QtWidgets.QWidget(ResultWindow)
        layout = QtWidgets.QVBoxLayout(self.centralwidget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        splitter = QtWidgets.QSplitter(QtCore.Qt.Vertical, self.centralwidget)
        splitter.setChildrenCollapsible(False)

        charts = QtWidgets.QWidget(splitter)
        grid = QtWidgets.QGridLayout(charts)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)
        self.plotViews = []
        for index in range(len(self.plotFiles)):
            view = ImageView(charts)
            grid.addWidget(view, index // self.columns, index % self.columns)
            self.plotViews.append(view)

        textArea = QtWidgets.QScrollArea(splitter)
        textArea.setWidgetResizable(True)
        self.textLabel = QtWidgets.QLabel()
        self.textLabel.setObjectName("resultText")
        self.textLabel.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
        self.textLabel.setWordWrap(True)
        self.textLabel.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        self.textLabel.setText("Results")
        textArea.setWidget(self.textLabel)

        splitter.addWidget(charts)
        splitter.addWidget(textArea)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter, 1)

        buttons = QtWidgets.QHBoxLayout()
        buttons.addStretch(1)
        self.pushButton_4 = QtWidgets.QPushButton("Return", self.centralwidget)
        self.pushButton_4.clicked.connect(self.clickedReturn)
        buttons.addWidget(self.pushButton_4)
        layout.addLayout(buttons)

        ResultWindow.setCentralWidget(self.centralwidget)

    def showPlot(self, specialCases=None):
        for view, fileName in zip(self.plotViews, self.plotFiles):
            view.setImage(fileName)

    def updateText(self, new_text):
        self.textLabel.setText(new_text)

    def clickedReturn(self):
        self.window.close()


class VariableChartResultUi(ResultWindowUi):
    initialSize = (1700, 1200)


class AttributeChartResultUi(ResultWindowUi):
    initialSize = (1700, 700)


def chartFiles(prefix, count):
    return tuple("{}_{}.png".format(prefix, i) for i in range(1, count + 1))


class uiOrdinaryXR(VariableChartResultUi):
    title = "Ordinary XR Results"
    plotFiles = chartFiles("ordinaryXR", 6)

class uiOrdinaryXS(VariableChartResultUi):
    title = "Ordinary Xs Results"
    plotFiles = chartFiles("ordinaryXS", 6)

class uiOrdinaryC(AttributeChartResultUi):
    title = "Ordinary c Results"
    plotFiles = chartFiles("ordinaryC", 3)

class uiOrdinaryU(AttributeChartResultUi):
    title = "Ordinary u Results"
    plotFiles = chartFiles("ordinaryU", 3)

class uiOrdinaryP(AttributeChartResultUi):
    title = "Ordinary p Results"
    plotFiles = chartFiles("ordinaryP", 3)

class uiOrdinaryNP(AttributeChartResultUi):
    title = "Ordinary np Results"
    plotFiles = chartFiles("ordinaryNP", 3)


class uiZNumberXR(VariableChartResultUi):
    title = "Z Number XR Results"
    plotFiles = chartFiles("zNumberXR", 6)

class uiZNumberXS(VariableChartResultUi):
    title = "Z Number Xs Results"
    plotFiles = chartFiles("zNumberXS", 6)

class uiZNumberC(AttributeChartResultUi):
    title = "Z Number c Results"
    plotFiles = chartFiles("zNumberC", 3)

class uiZNumberU(AttributeChartResultUi):
    title = "Z Number u Results"
    plotFiles = chartFiles("zNumberU", 3)

class uiZNumberP(AttributeChartResultUi):
    title = "Z Number p Results"
    plotFiles = chartFiles("zNumberP", 3)

class uiZNumberNP(AttributeChartResultUi):
    title = "Z Number np Results"
    plotFiles = chartFiles("zNumberNP", 3)


class uiIntuitionisticXR(VariableChartResultUi):
    title = "Intuitionistic XR Results"
    plotFiles = chartFiles("intuitionisticXR", 6)

class uiIntuitionisticXS(VariableChartResultUi):
    title = "Intuitionistic Xs Results"
    plotFiles = chartFiles("intuitionisticXS", 6)

class uiIntuitionisticC(AttributeChartResultUi):
    title = "Intuitionistic c Results"
    plotFiles = chartFiles("intuitionisticC", 3)

class uiIntuitionisticU(AttributeChartResultUi):
    title = "Intuitionistic u Results"
    plotFiles = chartFiles("intuitionisticU", 3)

class uiIntuitionisticP(AttributeChartResultUi):
    title = "Intuitionistic p Results"
    plotFiles = chartFiles("intuitionisticP", 3)

class uiIntuitionisticNP(AttributeChartResultUi):
    title = "Intuitionistic np Results"
    plotFiles = chartFiles("intuitionisticNP", 3)


class uiPythagoreanXR(VariableChartResultUi):
    title = "Pythagorean XR Results"
    plotFiles = chartFiles("pythagoreanXR", 6)

class uiPythagoreanXS(VariableChartResultUi):
    title = "Pythagorean Xs Results"
    plotFiles = chartFiles("pythagoreanXS", 6)

class uiPythagoreanC(AttributeChartResultUi):
    title = "Pythagorean c Results"
    plotFiles = chartFiles("pythagoreanC", 3)

class uiPythagoreanU(AttributeChartResultUi):
    title = "Pythagorean u Results"
    plotFiles = chartFiles("pythagoreanU", 3)

class uiPythagoreanP(AttributeChartResultUi):
    title = "Pythagorean p Results"
    plotFiles = chartFiles("pythagoreanP", 3)

class uiPythagoreanNP(AttributeChartResultUi):
    title = "Pythagorean np Results"
    plotFiles = chartFiles("pythagoreanNP", 3)


class uiFermateanXR(VariableChartResultUi):
    title = "Fermatean XR Results"
    plotFiles = chartFiles("fermateanXR", 6)

class uiFermateanXS(VariableChartResultUi):
    title = "Fermatean Xs Results"
    plotFiles = chartFiles("fermateanXS", 6)

class uiFermateanC(AttributeChartResultUi):
    title = "Fermatean c Results"
    plotFiles = chartFiles("fermateanC", 3)

class uiFermateanU(AttributeChartResultUi):
    title = "Fermatean u Results"
    plotFiles = chartFiles("fermateanU", 3)

class uiFermateanP(AttributeChartResultUi):
    title = "Fermatean p Results"
    plotFiles = chartFiles("fermateanP", 3)

class uiFermateanNP(AttributeChartResultUi):
    title = "Fermatean np Results"
    plotFiles = chartFiles("fermateanNP", 3)


class uiPictureXR(VariableChartResultUi):
    title = "Picture XR Results"
    plotFiles = chartFiles("pictureXR", 6)

class uiPictureXS(VariableChartResultUi):
    title = "Picture Xs Results"
    plotFiles = chartFiles("pictureXS", 6)

class uiPictureC(AttributeChartResultUi):
    title = "Picture c Results"
    plotFiles = chartFiles("pictureC", 3)

class uiPictureU(AttributeChartResultUi):
    title = "Picture u Results"
    plotFiles = chartFiles("pictureU", 3)

class uiPictureP(AttributeChartResultUi):
    title = "Picture p Results"
    plotFiles = chartFiles("pictureP", 3)

class uiPictureNP(AttributeChartResultUi):
    title = "Picture np Results"
    plotFiles = chartFiles("pictureNP", 3)


class uiSphericalXS(VariableChartResultUi):
    title = "Spherical Xs Results"
    plotFiles = chartFiles("sphericalXS", 6)

class uiSphericalC(AttributeChartResultUi):
    title = "Spherical c Results"
    plotFiles = chartFiles("sphericalC", 3)

class uiSphericalU(AttributeChartResultUi):
    title = "Spherical u Results"
    plotFiles = chartFiles("sphericalU", 3)

class uiSphericalP(AttributeChartResultUi):
    title = "Spherical p Results"
    plotFiles = chartFiles("sphericalP", 3)

class uiSphericalNP(AttributeChartResultUi):
    title = "Spherical np Results"
    plotFiles = chartFiles("sphericalNP", 3)


class uiNeutrosophicXR(VariableChartResultUi):
    title = "Neutrosophic XR Results"
    plotFiles = chartFiles("neutrosophicXR", 6)

class uiNeutrosophicXS(VariableChartResultUi):
    title = "Neutrosophic Xs Results"
    plotFiles = chartFiles("neutrosophicXS", 6)

class uiNeutrosophicC(AttributeChartResultUi):
    title = "Neutrosophic c Results"
    plotFiles = chartFiles("neutrosophicC", 3)

class uiNeutrosophicU(AttributeChartResultUi):
    title = "Neutrosophic u Results"
    plotFiles = chartFiles("neutrosophicU", 3)

class uiNeutrosophicP(AttributeChartResultUi):
    title = "Neutrosophic p Results"
    plotFiles = chartFiles("neutrosophicP", 3)

class uiNeutrosophicNP(AttributeChartResultUi):
    title = "Neutrosophic np Results"
    plotFiles = chartFiles("neutrosophicNP", 3)


class uiSphericalXR(object):
    """Spherical x-R results in one scroll area: Round 1 charts and normality check,
    the same for the current round, capability table, round summary and result text.
    """

    def setupUi(self, ResultWindow):
        self.window = ResultWindow
        ResultWindow.setObjectName("ResultWindow")
        ResultWindow.setWindowTitle("Spherical XR Results")
        fitToScreen(ResultWindow, 1700, 1000)
        self.reanalyzeCallback = None
        self.subgroupCount = 0
        self.showCurrentRound = False

        self.centralwidget = QtWidgets.QWidget(ResultWindow)
        layout = QtWidgets.QVBoxLayout(self.centralwidget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        self.scrollArea = QtWidgets.QScrollArea(self.centralwidget)
        self.scrollArea.setWidgetResizable(True)
        content = QtWidgets.QWidget()
        grid = QtWidgets.QGridLayout(content)
        grid.setContentsMargins(0, 0, 6, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)
        self.scrollArea.setWidget(content)
        layout.addWidget(self.scrollArea, 1)

        self.round1XView = ImageView(content, minimumHeight=200, followWidth=True)
        self.round1RView = ImageView(content, minimumHeight=200, followWidth=True)
        self.currentXView = ImageView(content, minimumHeight=200, followWidth=True)
        self.currentRView = ImageView(content, minimumHeight=200, followWidth=True)
        self.round1NormalityView = ImageView(content, followWidth=True)
        self.currentNormalityView = ImageView(content, followWidth=True)
        self.capabilityView = ImageView(content, followWidth=True)
        self.summaryView = ImageView(content, followWidth=True)
        grid.addWidget(self.round1XView, 0, 0)
        grid.addWidget(self.round1RView, 0, 1)
        grid.addWidget(self.round1NormalityView, 1, 0, 1, 2)
        grid.addWidget(self.currentXView, 2, 0)
        grid.addWidget(self.currentRView, 2, 1)
        grid.addWidget(self.currentNormalityView, 3, 0, 1, 2)
        grid.addWidget(self.centred(content, self.capabilityView), 4, 0, 1, 2)
        grid.addWidget(self.centred(content, self.summaryView), 5, 0, 1, 2)

        self.textLabel = QtWidgets.QLabel(content)
        self.textLabel.setObjectName("resultText")
        self.textLabel.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
        self.textLabel.setWordWrap(True)
        self.textLabel.setTextInteractionFlags(QtCore.Qt.TextSelectableByMouse)
        textFont = QtGui.QFont("Consolas")
        textFont.setStyleHint(QtGui.QFont.Monospace)
        textFont.setFixedPitch(True)
        textFont.setPointSize(10)
        self.textLabel.setFont(textFont)
        self.textLabel.setText("Results")
        grid.addWidget(self.textLabel, 6, 0, 1, 2)

        controls = QtWidgets.QHBoxLayout()
        controls.addWidget(QtWidgets.QLabel("Subgroups to exclude (e.g. 2, 24):", self.centralwidget))
        self.excludeEdit = QtWidgets.QLineEdit(self.centralwidget)
        controls.addWidget(self.excludeEdit, 1)
        self.reanalyzeButton = QtWidgets.QPushButton("Re-analyze", self.centralwidget)
        self.reanalyzeButton.setObjectName("primaryButton")
        self.reanalyzeButton.clicked.connect(self.clickedReanalyze)
        controls.addWidget(self.reanalyzeButton)
        self.pushButton_4 = QtWidgets.QPushButton("Return", self.centralwidget)
        self.pushButton_4.clicked.connect(self.clickedReturn)
        controls.addWidget(self.pushButton_4)
        layout.addLayout(controls)

        ResultWindow.setCentralWidget(self.centralwidget)

    @staticmethod
    def centred(parent, view):
        """Wrap a table image so that it takes about three quarters of the width."""
        box = QtWidgets.QWidget(parent)
        row = QtWidgets.QHBoxLayout(box)
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch(1)
        row.addWidget(view, 6)
        row.addStretch(1)
        view.boxWidget = box
        return box

    def setReanalyze(self, callback, excluded, subgroupCount):
        self.reanalyzeCallback = callback
        self.subgroupCount = subgroupCount
        self.showCurrentRound = len(excluded) > 0
        self.excludeEdit.setText(", ".join(str(i + 1) for i in excluded))

    def clickedReanalyze(self):
        if self.reanalyzeCallback is None:
            return
        text = self.excludeEdit.text().replace(";", ",").replace(" ", ",")
        try:
            numbers = sorted(set(int(v) for v in text.split(",") if v.strip() != ""))
        except ValueError:
            QtWidgets.QMessageBox.warning(self.window, "Warning", "Enter subgroup numbers separated by commas, e.g. 2, 24.")
            return
        if any(v < 1 or v > self.subgroupCount for v in numbers):
            QtWidgets.QMessageBox.warning(self.window, "Warning", "Subgroup numbers must be between 1 and {}.".format(self.subgroupCount))
            return
        self.reanalyzeCallback([v - 1 for v in numbers])

    def showPlot(self):
        self.round1XView.setImage("sphericalXR_1.png")
        self.round1RView.setImage("sphericalXR_4.png")
        self.round1NormalityView.setImage("sphericalXR_norm.png")
        for view, fileName in ((self.currentXView, "sphericalXR_1b.png"), (self.currentRView, "sphericalXR_4b.png"),
                               (self.currentNormalityView, "sphericalXR_normb.png")):
            if self.showCurrentRound:
                view.setImage(fileName)
                view.show()
            else:
                view.clear()
                view.hide()
        self.summaryView.setImage("sphericalXR_table.png")
        capabilityBox = self.capabilityView.boxWidget
        if os.path.exists("sphericalXR_cap.png"):
            if not self.capabilityView.setImage("sphericalXR_cap.png"):
                QtWidgets.QMessageBox.warning(self.window, "Capability table",
                    "The capability table image could not be loaded:\n{}".format(os.path.abspath("sphericalXR_cap.png")))
            capabilityBox.show()
        else:
            self.capabilityView.clear()
            capabilityBox.hide()
        self.scrollArea.verticalScrollBar().setValue(0)

    def updateText(self, new_text):
        self.textLabel.setText(new_text)

    def clickedReturn(self):
        self.window.close()
