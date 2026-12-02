# -*- coding: utf-8 -*-
"""
.. note:: LEnsE - Institut d'Optique - version 1.0

.. moduleauthor:: Julien VILLEMEJANE (PRAG LEnsE) <julien.villemejane@institutoptique.fr>
Creation : march/2025
"""
import sys
import numpy as np
from lensepy import translate
from lensepy_app import *
from lensepy_app.appli import *
from lensepy_app.widgets import Wavefront2D, Wavefront3D, ViewLink
from lensepy_app.modules.optics.zygo.interfer_control.interfer_control_view import PVRMSView
from lensepy_app.widgets.objects import *
from lensepy_app.appli._app.main_view import get_disp_mode
from PyQt6.QtWidgets import (
    QDialog, QLabel, QCheckBox, QPushButton, QVBoxLayout, QHBoxLayout, QWidget,
    QVBoxLayout, QGridLayout,
    QApplication,
    QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox, QSlider
)
from PyQt6 import sip


class Surface2D3DView(ModuleWidget):
    def __init__(self, title, parent=None, colormap='plasma'):
        super().__init__(parent=parent)
        self.title = title
        self.surface = None

        layout = QHBoxLayout()
        self.setLayout(layout)

        self.left_view = Wavefront2D(translate('unwrapped_2D_surface'),
                                     parent=self.controller, colormap=colormap)
        self.right_view = Wavefront3D(translate('unwrapped_3D_surface'),
                                      parent=self.controller,
                                      disp_cmap=False, colormap=colormap,
                                      initial_distance=3, z_scale=0.5)

        layout.addWidget(self.left_view, 1)
        layout.addWidget(self.right_view, 1)
        self.viewlink = ViewLink(self.left_view, self.right_view,
                                 pan=True, zoom=False,)
        self.viewlink.set_enabled(True)

    def set_surface(self, surface, mask=None):
        self.surface = surface
        if mask is not None:
            self.mask = mask
            self.left_view.set_data(surface, mask)
            self.right_view.set_data(surface, mask)
        else:
            self.mask = None
            self.left_view.set_data(surface)
            self.right_view.set_data(surface)


display_options_values = [
    'results',
    'surface_slice',
    'psf_slice',
    'ftm_slice',
    'circled_energy'
]

class SecondResultsWidget(ModuleWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        # Chart selection
        display_options_values_tr = [translate(x)
                                     for x in display_options_values]
        self.chart_select_combo = ComboBoxBloc(translate('results_chart'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False)
        self.results_widget = QWidget()

        main_layout.addWidget(self.chart_select_combo)
        main_layout.addWidget(self.results_widget)
        main_layout.addStretch()

        self.chart_select_combo.selection_changed.connect(self.handle_selection_changed)

    def _replace_results_widget(self, new_widget):
        if self.results_widget is not None and not sip.isdeleted(self.results_widget):
            self.results_widget.deleteLater()
        self.top_right = new_widget
        self.repaint()

    def handle_selection_changed(self, value):
        """
        :param value:
            'results',
            'surface_slice',
            'psf_slice',
            'ftm_slice',
            'circled_energy'
        """
        wavelength = float(self.controller.get_variables('wavelength')) * 1e-9
        pad_factor = float(self.controller.get_variables('pad_factor'))
        f_number = float(self.controller.get_variables('f_number'))
        N_size = self.controller.get_variables('psf_results')['psf'].shape[0]
        # Axis construction for PSF
        # TO CHANGE IF AXIS ARE NOT GOOD !!
        image_radius = wavelength * f_number
        x_ax_surface = np.linspace(-N_size // 2, N_size // 2 - 1, N_size) * image_radius / pad_factor * 1e6  # um

        # Process depending on top/bot and data to display
        if value == translate('results'):
            widget = self._display_results()
        elif value == translate('surface_slice'):
            widget = QWidget()
        elif value == translate('psf_slice'):
            widget = self._display_psf_slice(x_ax_surface, max=True)
        elif value == translate('ftm_slice'):
            # FOR FTM / CHANGE X AXIS !!
            widget = self._display_ftm_slice(x_ax_surface)
        elif value == translate('circled_energy'):
            # FOR CIRCLED / CHANGE X AXIS !!
            widget = self._display_circled_energy(x_ax_surface)
        else:
            widget = QWidget()

        self._replace_results_widget(widget)

    def _display_results(self):
        widget = ResultsWidget(parent=self.controller)
        return widget


class ResultsWidget(ModuleWidget):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        results_layout = QVBoxLayout()
        self.setLayout(results_layout)
        size = '' if self.global_mode == 'CLASSIC' else 's'
        # PV/RMS displayed (for uncorrected phase)
        self.label_pv_rms = QLabel(translate('label_pv_rms_uncorrected'))
        self.label_pv_rms.setStyleSheet(STYLE_H3[self.global_theme][self.global_mode])
        self.pv_rms = PVRMSView(size, parent=self.controller)
        results_layout.addWidget(self.label_pv_rms)
        results_layout.addWidget(self.pv_rms)

        self.strehl_ratio = LabelWidget(translate('strehl_ratio'), size=size,
                                        parent=self.controller)
        results_layout.addWidget(self.strehl_ratio)

def main():
    import numpy as np
    SIZE = 500
    # Grille spatiale
    x = np.linspace(-5, 5, SIZE)
    y = np.linspace(-5, 5, SIZE)
    X, Y = np.meshgrid(x, y)

    # Distance radiale
    R = np.sqrt(X ** 2 + Y ** 2)

    # Paramètres du front d'onde
    lambda_ = 4  # longueur d'onde
    k = 2 * np.pi / lambda_

    # Surface représentant le front d'onde
    Z = np.sin(k * R)

    ### REAL DATA
    from lensepy.optics.zygo import DataSet, PhaseModel
    from matplotlib import pyplot as plt
    nb_of_images_per_set = 5
    file_path = '../../../../../../../lensepy-data/optics/zygo/test3.mat'
    data_set = DataSet()
    data_set.load_images_set_from_file(file_path)
    data_set.load_masks_from_file(file_path)

    phase_test = PhaseModel(data_set)

    ## Test class
    phase_test.prepare_data()

    if phase_test.process_wrapped_phase() is False:
        return
    wrapped = phase_test.get_wrapped_phase()
    if phase_test.process_unwrapped_phase() is False:
        return
    unwrapped = phase_test.get_unwrapped_phase()
    mask = phase_test.get_mask()

    app = QApplication(sys.argv)
    window = Surface2D3DView('Test')
    window.set_surface(unwrapped, mask)
    window.show()
    sys.exit(app.exec())

def main2():
    app = QApplication(sys.argv)
    window = ResultsWidget()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main2()