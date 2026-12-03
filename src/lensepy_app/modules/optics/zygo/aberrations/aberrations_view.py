# -*- coding: utf-8 -*-
"""
.. note:: LEnsE - Institut d'Optique - version 1.0

.. moduleauthor:: Julien VILLEMEJANE (PRAG LEnsE) <julien.villemejane@institutoptique.fr>
Creation : march/2025
"""
import sys
from lensepy import translate
from lensepy_app import *
from lensepy_app.appli import *
from lensepy_app.widgets import Surface2DView
from lensepy_app.widgets import Surface2D, Surface3D, Wavefront2D
from lensepy.images.conversion import downsample_and_upscale
from lensepy_app.widgets.objects import *
from lensepy_app.widgets.image_cross_sections import *
from PyQt6.QtWidgets import (
    QLabel, QHBoxLayout, QWidget, QCheckBox,
    QVBoxLayout, QApplication
)
from PyQt6.QtCore import pyqtSignal


display_options_values = [
    'psf_and_slice',
    'psf_only',
    'psf_log',
    'psf_slice',
    'ftm_and_slice',
    'ftm_only',
    'ftm_slice',
    'circled_energy'
]


class AnalysisInProgressView(ModuleWidget):
    """Analysis in progress."""
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        layout = QVBoxLayout()
        self.text = translate('analysis_in_progress')
        self.label = QLabel(self.text)
        self.label.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        layout.addWidget(self.label)
        self.setLayout(layout)

    def update_text(self, step: 0):
        self.text = translate('analysis_in_progress')
        if step >= 1:
            self.text += '\n'+translate('analysis_phase_ok')
        if step >= 2:
            self.text += '\n'+translate('analysis_auto_mask_ok')
        if step >= 3:
            self.text += '\n'+translate('analysis_surface_ok')
        if step >= 4:
            self.text += '\n'+translate('analysis_zernike_ok')

        self.label.setText(self.text)
        self.label.repaint()


class PSFInProgressView(ModuleWidget):
    """Analysis in progress."""
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        layout = QVBoxLayout()
        self.text = translate('psf_in_progress')
        self.label = QLabel(self.text)
        self.label.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        layout.addWidget(self.label)
        self.setLayout(layout)

    def update_text(self, step: 0):
        self.text = translate('psf_in_progress')
        if step >= 1:
            self.text += '\n'+translate('psf_phase_ok')
        if step >= 2:
            self.text += '\n'+translate('ftm_strehl_ok')
        if step >= 3:
            self.text += '\n'+translate('circled_energy_ok')

        self.label.setText(self.text)
        self.label.repaint()


class SurfaceOptionsView(ModuleWidget):

    def __init__(self, parent=None, colormap='viridis'):
        super().__init__(parent=parent)
        self.colormap = colormap
        self.main_layout = QHBoxLayout()
        self.setLayout(self.main_layout)

        self.surface = QWidget()
        self.interfero = Wavefront2D(translate('interferogram'),
                                     parent=self.controller, colormap='gray',
                                     label_z=translate('inter_intensity'))
        self.main_layout.addWidget(self.interfero, 1)
        self.main_layout.addWidget(self.surface, 1)

    def set_interfero(self, interfero):
        self.interfero.set_data(interfero)

    def set_surface(self, surface):
        # 1. Créer le nouveau widget Surface2D (et éviter de le recréer inutilement s'il existe déjà)
        if not isinstance(self.surface, Surface2D):
            new_surface = Surface2D(
                title=translate('unwrapped_2D_surface'),
                parent=self.controller,
                colormap=self.colormap,
                n_contours=5,
                cbar_title=translate('phase_z_label'),
            )
            self.main_layout.replaceWidget(self.surface, new_surface)
            self.surface.deleteLater()
            self.surface = new_surface
        # Downsampling
        new_surface, _ = downsample_and_upscale(surface, 8)
        self.surface.set_data(new_surface)


class OptionsView(ModuleWidget):

    selection_changed = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        layout = QVBoxLayout()
        self.setLayout(layout)
        display_options_values_tr = [translate(x)
                                     for x in display_options_values]

        self.top_right_option = ComboBoxBloc(translate('top_right_option'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False,
                                             vertical=True)
        self.bot_right_option = ComboBoxBloc(translate('bot_right_option'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False,
                                             vertical=True)
        self.info_option = PSFInProgressView(parent=self.controller)

        layout.addWidget(self.top_right_option)
        self.top_right_option.hide()
        layout.addWidget(make_hline())
        layout.addWidget(self.bot_right_option)
        self.bot_right_option.hide()
        layout.addStretch()
        layout.addWidget(self.info_option)

        # Signals
        self.top_right_option.selection_changed.connect(self.handle_selection_changed)
        self.bot_right_option.selection_changed.connect(self.handle_selection_changed)

    def set_visible(self, step, value=True):
        if value:
            self.top_right_option.show()
            self.bot_right_option.show()
            self.info_option.hide()
        else:
            self.top_right_option.hide()
            self.bot_right_option.hide()
            self.update_info(step)

    def update_info(self, step):
        self.info_option.show()
        self.info_option.update_text(step)

    def handle_selection_changed(self):
        sender = self.sender()
        if sender == self.top_right_option:
            value = sender.get_text()
            self.selection_changed.emit('top', value)
        elif sender == self.bot_right_option:
            value = sender.get_text()
            self.selection_changed.emit('bot', value)


class MainGraphView(ModuleWidget):

    def __init__(self, parent=None, colormap='plasma'):
        super().__init__(parent=parent)

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Main objects
        self.main_chart = ImageCrossSections(parent=self.controller, cmap=colormap)
        # Parameters zone
        self.parameters_widget = QWidget()
        self.parameters_layout = QHBoxLayout()
        self.parameters_widget.setLayout(self.parameters_layout)
        display_options_values_tr = [translate(x)
                                     for x in display_options_values]

        self.chart_combo = ComboBoxBloc(translate('top_right_option'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False,
                                             vertical=True)
        self.parameters_layout.addWidget(self.chart_combo)

        layout.addWidget(self.parameters_widget, 1)
        #layout.addWidget(self.main_chart, 7)



def main():

    app = QApplication(sys.argv)
    window = MainGraphView()
    '''
    window.set_coeffs([1.01, -3.3, 2.5, 5.2, -6.7, 1.01,
                       -3.3, 2.5, 5.2, -6.7, 1.01, -3.3,
                       2.5, 5.2, -6.7, 1.01, -3.3, 2.5,
                       5.2, -0.7, 1.01, -0.3, 2.5, 5.2,
                       -6.7, 0.01, 0, 0.5, 5.2, -6.7,
                       1.01, -3.3, 2.5, 5.2, -0.7, 1.01, 0.5])
    window.set_pv_rms_uncorrected(1.5, -0.2, 'nm')
    '''
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()