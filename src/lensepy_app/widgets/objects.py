__all__ = ['message_box', 'make_hline', 'make_vline',
           'SelectWidget', 'LabelWidget', 'LabelValueWidget',
           'SliderBloc', 'VerticalGauge', 'LineEditWidget',
           'SliderBlocVertical', 'ImageDisplayWithCrosshair',
           'ImageDisplayWidget', 'HistogramWidget', 'XYChartWidget',
           'XYMultiChartWidget', 'CircleWidget', 'ComboBoxBloc',
           'ProgressBarView', 'QProgressBar', 'SwitchWidget', 'LabelWidget',
           'VerticalCenteredGauge', 'VerticalCenteredGaugeTitle']

from PyQt6.QtGui import QColor, QBrush, QPainter
from lensepy_app.widgets.switch import SwitchWidget
from lensepy_app.widgets.widget_progress_bar import ProgressBarView, QProgressBar
from lensepy_app.widgets.image_display_widget import ImageDisplayWidget, ImageDisplayWithCrosshair
from lensepy_app.widgets.histogram_widget import HistogramWidget
from lensepy_app.widgets.xy_multi_chart_widget import XYMultiChartWidget
from lensepy_app.widgets.widget_combobox import ComboBoxBloc
from lensepy_app.appli._app.main_view import get_disp_mode
from lensepy_app.widgets.widget_xy_chart import XYChartWidget
from lensepy_app.appli._app.main_view import get_disp_mode
from PyQt6.QtCore import Qt, pyqtSignal, QRectF, QRect
from PyQt6.QtGui import QPainter, QColor, QPen
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QComboBox,
    QVBoxLayout, QLineEdit, QSlider, QProgressBar,
    QSizePolicy, QFrame, QMessageBox, QToolTip)
from lensepy_app import *
from lensepy_app.appli import *


def message_box(warning="Warning - No File Loaded", text="", css_style=''):
    """Open a warning dialog box."""
    dlg = QMessageBox()
    if css_style != '':
        dlg.setStyleSheet(css_style)
    dlg.setWindowTitle(warning)
    dlg.setText(text)
    dlg.setStandardButtons(
        QMessageBox.StandardButton.Ok
    )
    dlg.setIcon(QMessageBox.Icon.Warning)
    return dlg.exec()

def make_hline():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Sunken)
    return line

def make_vline():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.VLine)
    line.setFrameShadow(QFrame.Shadow.Sunken)
    return line


class SelectWidget(ModuleWidget):
    """
    Widget including a select list.
    """
    choice_selected = pyqtSignal(str)

    def __init__(self, title: str, values: list, units: str = None,
                 parent=None):
        """

        :param title:   Title of the widget.
        :param values:  Values of the selection list.
        :param units:   Units of the data.
        """
        super().__init__(parent=parent)
        # Graphical objects
        self.label_title = QLabel(title)
        self.label_title.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        self.combo_box = QComboBox()
        self.combo_box.setStyleSheet(STYLE_COMBOBOX[self.global_theme][self.global_mode])
        self.combo_box.addItems(values)
        self.combo_box.currentIndexChanged.connect(self.handle_choice_selected)
        # Layout
        layout = QHBoxLayout()
        layout.addWidget(self.label_title, 2)
        layout.addWidget(self.combo_box, 2)
        if units is not None:
            self.label_units = QLabel(units)
            layout.addWidget(self.label_units, 1)
        self.setLayout(layout)

    def handle_choice_selected(self):
        """
        Action performed when the colormode choice changed.
        """
        index = self.get_selected_index()
        value = self.get_selected_value()
        self.choice_selected.emit(str(index))

    def get_selected_value(self) -> str:
        """Get the selected value."""
        return self.combo_box.currentText()

    def get_selected_index(self) -> str:
        """Get the index of the selection."""
        return self.combo_box.currentIndex()

    def set_values(self, values: list[str]):
        """Update the list of values.
        :param values: List of values.
        """
        self.combo_box.clear()
        self.combo_box.addItems(values)

    def set_title(self, title: str):
        """
        Change the title of the selection object.
        :param title:   Title of the selection object.
        """
        self.label_title.setText(title)

    def set_choice(self, index):
        """
        Set the index of the selection.
        :param index: Index of the selection.
        """
        self.combo_box.setCurrentIndex(index)

    def set_enabled(self, value=True):
        """Set enabled state."""
        self.combo_box.setEnabled(value)


class SliderBloc(ModuleWidget):
    """
    Slider block combining a numeric input and a horizontal slider.
    Emits the current value whenever it changes.
    """

    slider_changed = pyqtSignal(float)

    def __init__(self, name: str, unit: str, min_value: float, max_value: float,
                 integer: bool = False, ratio:int = 100, parent=None) -> None:
        super().__init__(parent=parent)

        self.integer = integer
        self.unit = unit
        self.min_value = min_value
        self.max_value = max_value
        self.ratio = 1 if integer else ratio
        self.value = 0 #round(min_value + (max_value - min_value) / 3, 2)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # --- First line: label + input + unit ---
        self._init_value_line(name)

        # --- Second line: slider + min/max labels ---
        self._init_slider_line()

        self.update_block()

    # ----------------------------
    # Initialization subfunctions
    # ----------------------------

    def _styled_label(self, text: str, style: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(style)
        return label

    def _init_value_line(self, name: str):
        line = QHBoxLayout()
        self.value_line = LineEditWidget(name, str(self.value),self.unit, parent=self.controller)
        self.value_line.edit_changed.connect(self.handle_input_changed_finish)
        '''
        self.label_name = self._styled_label(f"{name}:", STYLE_H2[self.global_theme][self.global_mode])
        self.lineedit_value = QLineEdit(str(self.value))
        #self.lineedit_value.textEdited.connect(self.handle_input_changed)
        self.lineedit_value.editingFinished.connect(self.handle_input_changed_finish)
        self.label_unit = self._styled_label(self.unit, STYLE_H3[self.global_theme][self.global_mode])
        
        for widget in (self.label_name, self.lineedit_value, self.label_unit):
            line.addWidget(widget)
        line.setContentsMargins(0, 0, 0, 0)
        '''
        line.addWidget(self.value_line)
        container = QWidget()
        container.setLayout(line)
        self.layout.addWidget(container)

    def _init_slider_line(self):
        line = QHBoxLayout()
        self.label_min_value = self._styled_label(f"{self.min_value} {self.unit}", STYLE_H3[self.global_theme][self.global_mode])
        self.label_max_value = self._styled_label(f"{self.max_value} {self.unit}", STYLE_H3[self.global_theme][self.global_mode])

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(int(self.min_value * self.ratio), int(self.max_value * self.ratio))
        self.slider.valueChanged.connect(self.slider_position_changed)

        for widget in (self.label_min_value, self.slider, self.label_max_value):
            line.addWidget(widget)
        line.setContentsMargins(0, 0, 0, 0)

        container = QWidget()
        container.setLayout(line)
        self.layout.addWidget(container)

    # ----------------------------
    # Event handling
    # ----------------------------

    def slider_position_changed(self):
        self.value = self.slider.value() / self.ratio
        if self.integer:
            self.value = int(self.value)
        self.value_line.set_value(str(self.value))
        self.slider_changed.emit(self.value)

    def handle_input_changed(self):
        """Triggered when user edits the numeric value."""
        try:
            val = float(self.value_line.get_value())
        except ValueError:
            return

        self.value = self._clamp(val, self.min_value, self.max_value)

        self.slider.blockSignals(True)
        self.slider.setValue(int(self.value * self.ratio))
        self.slider.blockSignals(False)
        self.slider_changed.emit(self.value)

    def handle_input_changed_finish(self):
        """Triggered when user finishes to edit the numeric value."""
        try:
            val = float(self.value_line.get_value())
        except ValueError:
            val = self.value
            return
        self.slider.blockSignals(True)
        self.slider.setValue(int(self.value * self.ratio))
        self.slider.blockSignals(False)
        self.value = self._clamp(val, self.min_value, self.max_value)
        self.slider_changed.emit(self.value)
        self.update_block()

    # ----------------------------
    # Utilities
    # ----------------------------

    def update_block(self):
        """Sync text and slider position."""
        val = int(self.value) if self.integer else self.value
        self.value_line.set_value(str(val))
        self.slider.blockSignals(True)
        self.slider.setValue(int(val * self.ratio))
        self.slider.blockSignals(False)

    def get_value(self) -> float:
        return self.value

    def set_value(self, value: float):
        self.value = int(value) if self.integer else float(value)
        self.update_block()

    def set_min_max_slider_values(self, min_value: float, max_value: float, value: float | None = None):
        """Update slider bounds and optionally reset its current value."""
        self.min_value, self.max_value = min_value, max_value
        self.slider.setRange(int(min_value * self.ratio), int(max_value * self.ratio))
        if value is not None:
            self.set_value(value)
        self.label_min_value.setText(f"{min_value} {self.unit}")
        self.label_max_value.setText(f"{max_value} {self.unit}")

    def get_range(self):
        return self.min_value, self.max_value

    def set_enabled(self, enabled: bool):
        """Enable or disable the whole block."""
        self.slider.setEnabled(enabled)
        self.value_line.setEnabled(enabled)

    @staticmethod
    def _clamp(val, vmin, vmax):
        return max(vmin, min(vmax, val))


class SliderBlocVertical(ModuleWidget):
    """
    Slider block combining a numeric input and a vertical slider.
    Displays title above, slider in the center, and value below.
    Emits the current value whenever it changes.
    """

    slider_changed = pyqtSignal(float)

    def __init__(self, name: str, unit: str, min_value: float, max_value: float,
                 integer: bool = False, parent=None) -> None:
        super().__init__(parent=parent)

        self.integer = integer
        self.unit = unit
        self.min_value = min_value
        self.max_value = max_value
        self.ratio = 1 if integer else 100
        self.value = 0
        self.background_color = 'white'

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Slider title
        self.label_name = QLabel(name)
        self.label_name.setStyleSheet(f'{STYLE_H2[self.global_theme][self.global_mode]};'
                                      f'background-color: {self.background_color}')
        self.label_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.label_name)

        self._init_value_line()
        self._init_slider_section()

        self.update_block()

    # ----------------------------
    # Sous-fonctions d’initialisation
    # ----------------------------

    def _styled_label(self, text: str, style: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(style)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _init_slider_section(self):
        slider_layout = QVBoxLayout()
        slider_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Valeur max en haut
        self.label_max_value = self._styled_label(f"{self.max_value} {self.unit}",
                                                  STYLE_H3[self.global_theme][self.global_mode])
        slider_layout.addWidget(self.label_max_value)

        # Slider vertical
        self.slider = QSlider(Qt.Orientation.Vertical)
        self.slider.setRange(int(self.min_value * self.ratio), int(self.max_value * self.ratio))
        self.slider.setFixedHeight(150)
        self.slider.valueChanged.connect(self.slider_position_changed)
        slider_layout.addWidget(self.slider)

        # Valeur min en bas
        self.label_min_value = self._styled_label(f"{self.min_value} {self.unit}",
                                                  STYLE_H3[self.global_theme][self.global_mode])
        slider_layout.addWidget(self.label_min_value)

        self.layout.addLayout(slider_layout)

    def _init_value_line(self):
        value_layout = QHBoxLayout()
        value_layout.setContentsMargins(0, 0, 0, 0)
        value_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lineedit_value = QLineEdit(str(self.value))
        #self.lineedit_value.setFixedWidth(60)
        self.lineedit_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lineedit_value.editingFinished.connect(self.input_changed)
        value_layout.addWidget(self.lineedit_value)

        if self.unit != '':
            self.label_unit = self._styled_label(self.unit, styleH3)
            value_layout.addWidget(self.label_unit)

        container = QWidget()
        container.setLayout(value_layout)
        self.layout.addWidget(container)

    # ----------------------------
    # Gestion des événements
    # ----------------------------

    def slider_position_changed(self):
        self.value = self.slider.value() / self.ratio
        if self.integer:
            self.value = int(self.value)
        self.lineedit_value.setText(str(self.value))
        self.slider_changed.emit(self.value)

    def input_changed(self):
        try:
            val = float(self.lineedit_value.text())
        except ValueError:
            val = self.value

        self.value = self._clamp(val, self.min_value, self.max_value)
        self.update_block()
        self.slider_changed.emit(self.value)

    # ----------------------------
    # Méthodes utilitaires
    # ----------------------------

    def update_block(self):
        val = int(self.value) if self.integer else self.value
        self.lineedit_value.setText(str(val))
        self.slider.blockSignals(True)
        self.slider.setValue(int(val * self.ratio))
        self.slider.blockSignals(False)

    def get_value(self) -> float:
        return self.value

    def set_value(self, value: float):
        self.value = int(value) if self.integer else float(value)
        self.update_block()

    def set_min_max_slider_values(self, min_value: float, max_value: float, value: float | None = None):
        self.min_value, self.max_value = min_value, max_value
        self.slider.setRange(int(min_value * self.ratio), int(max_value * self.ratio))
        if value is not None:
            self.set_value(value)
        self.label_min_value.setText(f"{min_value} {self.unit}")
        self.label_max_value.setText(f"{max_value} {self.unit}")

    def set_enabled(self, enabled: bool):
        self.slider.setEnabled(enabled)
        self.lineedit_value.setEnabled(enabled)

    def set_background_color(self, bg_color):
        self.background_color = bg_color
        self.label_name.setStyleSheet(f"{styleH2};background-color: {self.background_color}")

    @staticmethod
    def _clamp(val, vmin, vmax):
        return max(vmin, min(vmax, val))


class LineEditWidget(ModuleWidget):
    """
    Widget for line edit, including a title.
    """
    edit_changed = pyqtSignal(str)
    edit_finished = pyqtSignal(str)

    def __init__(self, title:str='', value='', units='', parent=None):
        super().__init__(parent=parent)
        layout = QHBoxLayout()
        self.setLayout(layout)
        self.value = value
        self.units = units

        # Label
        self.label = QLabel(title)
        self.label.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        layout.addWidget(self.label, 1)
        # Line Edit
        self.line_edit = QLineEdit()
        self.line_edit.setStyleSheet(f"""
            QLineEdit {{
                {STYLE_LINEEDIT['FONT'][self.global_mode]}
                {STYLE_LINEEDIT[self.global_theme]['NORMAL']}
            }}

            QLineEdit:focus {{
                {STYLE_LINEEDIT[self.global_theme]['FOCUS']}
            }}

            QLineEdit:disabled {{
                {STYLE_LINEEDIT[self.global_theme]['DISABLED']}
            }}
        """)
        self.line_edit.setText(value)
        self.line_edit.textEdited.connect(self.handle_input_changed)
        self.line_edit.editingFinished.connect(self.handle_input_changed_finish)
        layout.addWidget(self.line_edit, 2)
        # Label for units
        self.units_label = QLabel(self.units)
        if units != '':
            layout.addWidget(self.units_label, 1)

    def update_block(self):
        """Sync text."""
        self.line_edit.setText(str(self.value))

    def handle_input_changed(self):
        """Triggered when user edits the numeric value."""
        try:
            val = float(self.line_edit.text())
        except ValueError:
            return
        self.value = self.line_edit.text()
        self.edit_changed.emit(self.value)

    def handle_input_changed_finish(self):
        """Triggered when user finishes to edit the numeric value."""
        try:
            val = float(self.line_edit.text())
        except ValueError:
            return
        self.value = self.line_edit.text()
        self.edit_changed.emit(self.value)
        self.edit_finished.emit(self.value)
        self.update_block()

    def set_value(self, value):
        """
        Set the widget value in the line edit object.
        :param value:   Value to set.
        """
        self.line_edit.setText(value)

    def set_enabled(self, value: bool=True):
        """
        Set the widget enabled.
        :param value:   True or False.
        """
        self.line_edit.setEnabled(value)

    def get_value(self):
        return self.line_edit.text()

    def set_background_color(self, bg_color):
        self.setStyleSheet(f'background-color: {bg_color}')


class VerticalGauge(QWidget):

    def __init__(self, parent=None, title="", min_value=0, max_value=100, min_width=50, min_height=500):
        """Create a vertical gauge.
        :param title: Title of the gauge.
        :param min_value: Minimum value of the gauge.
        :param max_value: Maximum value of the gauge.
        """
        super().__init__(parent)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.bg_color = BLUE_IOGS
        self.fg_color = ORANGE_IOGS

        # Label au-dessus
        self.label = QLabel(title)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet(styleH2)
        layout.addWidget(self.label)

        # Barre verticale
        self.progress = QProgressBar()
        self.progress.setOrientation(Qt.Orientation.Vertical)
        self.progress.setRange(min_value, max_value)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.progress.setMinimumWidth(min_width)
        self.progress.setMinimumHeight(min_height)

        layout.addWidget(self.progress, alignment=Qt.AlignmentFlag.AlignHCenter)

        # Custom Style
        style_pb = progress_bar_color(self.bg_color, self.fg_color)
        self.progress.setStyleSheet(style_pb)

        self.value_label = QLabel(' ')
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setStyleSheet(f"font-size:16px; padding:0px; color:{BLUE_IOGS};font-weight:bold;")
        layout.addWidget(self.value_label)

        self.setLayout(layout)

    def set_colors(self, bg_color, fg_color):
        """Set colors of the gauge."""
        self.bg_color = bg_color
        self.fg_color = fg_color
        style_pb = progress_bar_color(self.bg_color, self.fg_color)
        self.progress.setStyleSheet(style_pb)

    def set_value(self, value):
        """
        Update the value of the gauge.
        :param value: value to set
        """
        self.progress.setValue(int(value))
        self.value_label.setText(str(int(value)))
        self.repaint()

    def set_min_max_values(self, min_value, max_value):
        """
        Set min and max values.
        :param min_value: min value
        :param max_value: max value
        """
        self.progress.setRange(min_value, max_value)

    def set_title(self, text):
        """
        Set the title of the gauge.
        :param text: title
        """
        self.label.setText(text)


class VerticalCenteredGauge(QWidget):

    def __init__(self, parent=None, min_value=0, max_value=100, min_width=10, min_height=50):
        super().__init__(parent)

        self.minimum = min_value
        self.maximum = max_value
        self.value = 0

        self.bg_color = QColor("#E0E0E0")
        self.fg_color = QColor("#F44336")

        self.setMouseTracking(True)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.setMinimumWidth(min_width)
        self.setMinimumHeight(min_height)

    def set_colors(self, bg_color, fg_color):
        """Set colors of the gauge."""
        self.bg_color = QColor(bg_color)
        self.fg_color = QColor(fg_color)
        self.update()

    def set_range(self, min_value, max_value):
        """
        Set min and max values.
        :param min_value: min value
        :param max_value: max value
        """
        self.minimum = min_value
        self.maximum = max_value
        self.update()

    def set_value(self, value):
        self.value = max(self.minimum,
                         min(self.maximum, value))
        self.update()

    def get_value(self):
        return self.value

    def mouseMoveEvent(self, event):
        """Affiche la valeur de la jauge au passage de la souris."""

        QToolTip.showText(
            event.globalPosition().toPoint(),
            f"{self.value:g}",
            self
        )

        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        """Masque l'infobulle lorsque la souris quitte la jauge."""

        QToolTip.hideText()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        w = self.width()
        h = self.height()
        margin = 1

        bar_rect = QRect(
            0,
            margin,
            w,
            h - 2 * margin
        )

        # fond uniforme
        painter.fillRect(bar_rect, self.bg_color)

        center_y = bar_rect.center().y()

        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawLine(
            bar_rect.left(),
            center_y,
            bar_rect.right(),
            center_y
        )

        if self.value > 0:
            ratio = self.value / self.maximum

        if self.value < 0:
            ratio = self.value / self.minimum

        if self.value > 0:
            filled_height = int(
                (bar_rect.height() / 2) * ratio
            )
            rect = QRect(
                bar_rect.left(),
                center_y - filled_height,
                bar_rect.width(),
                filled_height
            )
            painter.fillRect(rect, self.fg_color)

        elif self.value < 0:
            filled_height = int(
                (bar_rect.height() / 2) * ratio
            )
            rect = QRect(
                bar_rect.left(),
                center_y,
                bar_rect.width(),
                filled_height
            )
            painter.fillRect(rect, self.fg_color)


class VerticalCenteredGaugeTitle(ModuleWidget):
    """
    Slider block combining a numeric input and a vertical slider.
    Displays title above, slider in the center, and value below.
    Emits the current value whenever it changes.
    """

    slider_changed = pyqtSignal(float)

    def __init__(self, name: str, unit: str, min_value: float, max_value: float,
                 integer: bool = False, min_width = 10, min_height = 100,
                 parent=None) -> None:
        super().__init__(parent=parent)

        self.integer = integer
        self.unit = unit
        self.min_value = min_value
        self.max_value = max_value
        self.min_width = min_width
        self.min_height = min_height
        self.ratio = 1 if integer else 100
        self.value = 0
        self.background_color = 'white'

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Slider title
        self.label_name = QLabel(name)
        self.label_name.setStyleSheet(f'{STYLE_H2[self.global_theme][self.global_mode]}'
                                      f';background-color: {self.background_color}')
        self.label_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.label_name)

        self._init_value_line()
        self._init_slider_section()

        self.update_block()

    # Init SubFuntions

    def _styled_label(self, text: str, style: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(style)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _init_slider_section(self):
        slider_layout = QVBoxLayout()
        slider_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Maximal Value
        self.label_max_value = self._styled_label(f"{self.max_value} {self.unit}",
                                                  STYLE_H3[self.global_theme][self.global_mode])
        slider_layout.addWidget(self.label_max_value)
        # Vertical Gauge
        self.gauge = VerticalCenteredGauge(min_width=self.min_width, min_height=self.min_height)
        self.gauge.set_range(int(self.min_value * self.ratio), int(self.max_value * self.ratio))
        slider_layout.addWidget(self.gauge)
        # Minimal value
        self.label_min_value = self._styled_label(f"{self.min_value} {self.unit}",
                                                  STYLE_H3[self.global_theme][self.global_mode])
        slider_layout.addWidget(self.label_min_value)

        self.layout.addLayout(slider_layout)

    def _init_value_line(self):
        value_layout = QHBoxLayout()
        value_layout.setContentsMargins(0, 0, 0, 0)
        value_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lineedit_value = QLineEdit(str(self.value))
        #self.lineedit_value.setFixedWidth(60)
        self.lineedit_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lineedit_value.editingFinished.connect(self.input_changed)
        value_layout.addWidget(self.lineedit_value)

        if self.unit != '':
            self.label_unit = self._styled_label(self.unit,
                                                 STYLE_H3[self.global_theme][self.global_mode])
            value_layout.addWidget(self.label_unit)

        container = QWidget()
        container.setLayout(value_layout)
        self.layout.addWidget(container)

    # Events management

    def input_changed(self):
        try:
            val = float(self.lineedit_value.text())
        except ValueError:
            val = self.value

        self.value = self._clamp(val, self.min_value, self.max_value)
        self.update_block()
        self.slider_changed.emit(self.value)

    # Misc Functions

    def update_block(self):
        val = int(self.value) if self.integer else self.value
        self.lineedit_value.setText(str(val))
        self.gauge.set_value(int(val * self.ratio))

    def get_value(self) -> float:
        return self.value

    def set_value(self, value: float):
        self.value = int(value) if self.integer else float(value)
        self.update_block()

    def set_min_max_slider_values(self, min_value: float, max_value: float, value: float | None = None):
        self.min_value, self.max_value = min_value, max_value
        self.slider.setRange(int(min_value * self.ratio), int(max_value * self.ratio))
        if value is not None:
            self.set_value(value)
        self.label_min_value.setText(f"{min_value} {self.unit}")
        self.label_max_value.setText(f"{max_value} {self.unit}")

    def set_enabled(self, enabled: bool):
        self.slider.setEnabled(enabled)
        self.lineedit_value.setEnabled(enabled)

    def set_background_color(self, bg_color):
        self.background_color = bg_color
        self.gauge.set_colors('white', bg_color)
        self.label_name.setStyleSheet(f"{STYLE_H2[self.global_theme][self.global_mode]};"
                                      f"background-color: {self.background_color}")

    @staticmethod
    def _clamp(val, vmin, vmax):
        return max(vmin, min(vmax, val))


class CircleWidget(QWidget):
    def __init__(self, color="red", diameter=100):
        """Create a widget that displays a circle."""
        super().__init__()
        self.color = self._to_qcolor(color)
        self.diameter = diameter
        self.setMinimumSize(diameter, diameter)

    def _to_qcolor(self, color):
        """Convert different color formats to QColor."""
        if isinstance(color, QColor):
            return color
        elif isinstance(color, str):
            return QColor(color)
        elif isinstance(color, tuple) and len(color) in (3, 4):
            return QColor(*color)
        else:
            raise TypeError(f"Unsupported color type: {type(color)}")

    def change_color(self, new_color):
        self.color = self._to_qcolor(new_color)
        self.repaint()

    def paintEvent(self, event):
        """Draw the circle in the widget."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Color
        painter.setBrush(QBrush(self.color))
        painter.setPen(Qt.PenStyle.NoPen)
        # Process circle coordinates
        w = self.width()
        h = self.height()
        x = (w - self.diameter) / 2
        y = (h - self.diameter) / 2
        # Draw the circle
        circle_rect = QRectF(int(x), int(y), self.diameter, self.diameter)
        painter.drawEllipse(circle_rect)


class LabelWidget(ModuleWidget):

    def __init__(self, title='', value='', unit='', parent=None, size=''):
        super().__init__(parent=parent)

        if size == '':
            MINIMUM_WIDTH = 75
            MINIMUM_WIDTH2 = 30
        else:
            MINIMUM_WIDTH = 40
            MINIMUM_WIDTH2 = 20

        layout = QHBoxLayout()

        self.label = QLabel(title)
        self.label.setStyleSheet(STYLE_L[self.global_theme][self.global_mode])
        self.text = QLabel(value)
        self.text.setStyleSheet(STYLE_T[self.global_theme][self.global_mode])
        self.text.setMinimumWidth(MINIMUM_WIDTH)
        self.text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.unit = QLabel(unit)
        self.unit.setMinimumWidth(MINIMUM_WIDTH2)
        layout.addWidget(self.label)
        layout.addWidget(self.text)
        layout.addWidget(self.unit)
        self.setLayout(layout)

    def set_value(self, value, unit=''):
        self.text.setText(str(value))
        self.unit.setText(unit)

    def set_background_color(self, bg_color):
        self.setStyleSheet(f'background-color: {bg_color}')


class LabelValueWidget(ModuleWidget):

    def __init__(self, title='', value='', unit='', parent=None,
                 size='', ratio=0.5, tooltip=''):
        """
        Initialize a widget that displays a label.
        :param title: title of the Label
        :param value: value to display
        :param unit: unit of the widget
        :param ratio: ratio between label and value
        :param tooltip: tooltip to display
        """
        super().__init__(parent=parent)

        layout = QHBoxLayout()
        self.label = QLabel(title)
        self.label.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        self.text = QLabel(value)
        self.text.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        self.text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.unit = QLabel(unit)
        self.text.setStyleSheet(f'background-color: {LABEL_BG[self.global_theme]}')
        layout.addWidget(self.label, int(ratio*100))
        layout.addWidget(self.text, int((1-ratio)*100))
        if unit != '':
            layout.addWidget(self.unit)
        self.setLayout(layout)

        if tooltip:
            self.setToolTip(tooltip)

    def set_value(self, value, unit=''):
        self.text.setText(str(value))
        self.unit.setText(unit)

    def set_background_color(self, bg_color, t_color='black'):
        self.label.setStyleSheet(f'background-color: {bg_color}; color: {t_color};')


if __name__ == "__main__":
    def handle_slider_change(event):
        print(event)

    import sys
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    '''
    w = VerticalGauge(min_value=0, max_value=100)
    #w = VerticalGauge(title='Test', min_value=0, max_value=100)
    w.set_value(76)
    w.resize(400, 400)
    w.show()
    '''

    slider = SliderBloc('Test', 'ms', 0, 100)
    slider.slider_changed.connect(handle_slider_change)
    slider.set_value(15)
    slider.resize(400, 400)
    #slider.show()

    gauge = VerticalCenteredGauge(None, min_value=-20, max_value=20, min_width=1)
    gauge.resize(40, 400)
    gauge.set_colors('#FF00FF', 'black')
    gauge.set_value(-15)
    gauge.show()

    sys.exit(app.exec())