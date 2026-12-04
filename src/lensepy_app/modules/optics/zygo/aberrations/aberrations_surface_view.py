# -*- coding: utf-8 -*-
"""
.. note:: LEnsE - Institut d'Optique - version 1.0

.. moduleauthor:: Julien VILLEMEJANE (PRAG LEnsE) <julien.villemejane@institutoptique.fr>
Creation : march/2025
"""
import sys
import numpy as np
from PyQt6.QtCore import pyqtSignal
from lensepy import translate
from lensepy.utils.images import zoom_image_square, crop_square_radius
from lensepy_app import *
from lensepy_app.appli import *
from lensepy_app.widgets import Wavefront2D, Wavefront3D, ViewLink, LabelWidget
from lensepy_app.modules.optics.zygo.interfer_control.interfer_control_view import PVRMSView
from lensepy_app.widgets.objects import *
from lensepy.optics.zygo.phase import process_statistics_surface
from PyQt6.QtWidgets import (
    QLabel, QHBoxLayout, QWidget, QVBoxLayout,
    QApplication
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

    selection_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.displayed_info = translate('results')

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        self.last_selection = 0

        # Chart selection
        display_options_values_tr = [translate(x)
                                     for x in display_options_values]
        self.chart_select_combo = ComboBoxBloc(translate('results_chart'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False)
        self.chart_select_combo.setStyleSheet(STYLE_COMBOBOX[self.global_theme][self.global_mode])
        self.results_widget = ResultsWidget(self.controller)

        self.main_layout.addWidget(self.chart_select_combo)
        self.main_layout.addWidget(self.results_widget)
        self.main_layout.addStretch()
        # Signals
        self.chart_select_combo.selection_idx_changed.connect(self.handle_selection_changed)

    def _replace_results_widget(self, new_widget):
        if self.results_widget is not None and not sip.isdeleted(self.results_widget):
            self.main_layout.removeWidget(self.results_widget)
            self.results_widget.deleteLater()  # Libère la mémoire
        self.results_widget = new_widget
        self.main_layout.insertWidget(1, self.results_widget)

    def update_data(self):
        self.handle_selection_changed(self.last_selection)

    def handle_selection_changed(self, value):
        """
        :param value:
            'results',
            'surface_slice',
            'psf_slice',
            'ftm_slice',
            'circled_energy'
        """
        self.last_selection = value
        wavelength = float(self.controller.get_variables('wavelength')) * 1e-9
        pad_factor = float(self.controller.get_variables('pad_factor'))
        f_number = float(self.controller.get_variables('f_number'))
        N_size = self.controller.get_variables('psf_results')['psf'].shape[0]
        # Axis construction for PSF
        # TO CHANGE IF AXIS ARE NOT GOOD !!
        image_radius = wavelength * f_number
        x_ax_surface = np.linspace(-N_size // 2, N_size // 2 - 1, N_size) * image_radius / pad_factor * 1e6  # um
        # Process depending on top/bot and data to display
        self.displayed_info = value
        if display_options_values[value] == 'results':
            widget = self._display_results()
        elif display_options_values[value] == 'surface_slice':
            widget = self._display_surface_slice()
        elif display_options_values[value] == 'psf_slice':
            widget = self._display_psf_slice(x_ax_surface, max=True)
        elif display_options_values[value] == 'ftm_slice':
            # FOR FTM / CHANGE X AXIS !!
            widget = self._display_ftm_slice(x_ax_surface)
        elif display_options_values[value] == 'circled_energy':
            # FOR CIRCLED / CHANGE X AXIS !!
            widget = self._display_circled_energy(x_ax_surface)
        else:
            widget = QWidget()
        self._replace_results_widget(widget)
        self.selection_changed.emit(value)
        self.update()

    def update_results(self, pv=None, rms=None, strehl=None, units=''):
        if self.displayed_info == translate('results'):
            if pv is not None and rms is not None:
                self.results_widget.set_pv_rms(pv, rms, units=units)
            if strehl is not None:
                self.results_widget.set_strehl_ratio(strehl)

    def _display_results(self):
        widget = ResultsWidget(parent=self.controller)
        surface = self.get_variables('phase_results')['surface']
        pv, rms = process_statistics_surface(surface)
        widget.set_pv_rms(pv, rms)
        strehl = widget.get_variables('psf_results')['strehl']
        widget.set_strehl_ratio(strehl)
        return widget

    def _display_psf_slice(self, axis=None, max=False):
        psf = self.get_variables('psf_results')['psf']
        psf_p = self.get_variables('psf_results')['psf_perfect']
        # Zoom In ?
        psf_c, size_z = zoom_image_square(psf, threshold=0.001)
        psf_p = crop_square_radius(psf_p, size_z)
        # Axis construction (with zoom)
        N_size = psf.shape[0]
        N_zoom = psf_c.shape[0]
        borne_x1 = (N_size - N_zoom) // 2
        borne_x2 = borne_x1 + N_zoom
        if axis is not None:
            x_axis = axis[borne_x1:borne_x2]
        else:
            x_axis = np.linspace(0, N_size-1, N_size)
        # Find max of the image
        if max:
            # Find max in the image
            y_max, x_max = np.unravel_index(np.argmax(psf_c), psf_c.shape)
        else:
            y_max = N_zoom//2
        psf_c_line = psf_c[y_max, :]
        psf_p_line = psf_p[N_zoom//2, :]
        strehl_ratio = self.get_variables('psf_results')['strehl']
        data = [strehl_ratio*psf_c_line, psf_p_line]
        # Display
        widget = XYChartWidget(parent=self.controller)
        theme = self.controller.get_config('global_theme')
        widget.set_background(IMAGE_BG[theme])
        x_label = translate('x_axis_in_um')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, data, x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_psf_slice_label'),
                   translate('perfect_psf_slice_label')]
        widget.set_legend(legends)

        return widget

    def _display_ftm_slice(self, axis=None):
        ftm = self.get_variables('psf_results')['ftm']
        ftm_p = self.get_variables('psf_results')['ftm_perfect']
        # Axis construction (no zoom)
        N_size = ftm.shape[0]
        coeff = 1.5
        if axis is not None:
            x_axis = axis[N_size//2:int(coeff*N_size//2)]
        else:
            x_axis = np.linspace(0, int(coeff*N_size//2) - 1, int(coeff*N_size//2))
        ftm_c_line = ftm[N_size//2, N_size//2:int(coeff*N_size//2)]
        ftm_p_line = ftm_p[N_size//2, N_size//2:int(coeff*N_size//2)]
        data = [ftm_c_line, ftm_p_line]
        # Display
        widget = XYChartWidget(parent=self.controller)
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_freq')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, data, x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_ftm_slice_label'),
                   translate('perfect_ftm_slice_label')]
        widget.set_legend(legends)
        return widget

    def _display_circled_energy(self, axis=None):
        circ_c, circ_p = self.get_variables('psf_results')['circled_energy']

        x_axis = np.linspace(0, len(circ_c)-1, len(circ_c))
        # Display
        widget = XYChartWidget(parent=self.controller)
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_um')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, [circ_c, circ_p], x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_psf_slice_label'),
                   translate('perfect_psf_slice_label')]
        widget.set_legend(legends)
        return widget

    def _display_surface_slice(self, axis=None):
        surface = self.get_variables('phase_results')['surface_corr']
        n_y, n_x = surface.shape
        x_axis = np.linspace(-n_x//2, n_x//2 -1, n_x)
        # Display
        widget = XYChartWidget(parent=self.controller)
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_pixel')
        widget.set_colors(['white'])
        widget.set_data(x_axis, surface[n_x//2, :], x_label=x_label, y_label=translate('y_axis_lambda'))
        legends = [translate('surface_slice')]
        widget.set_legend(legends)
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

    def set_pv_rms(self, pv, rms, units=''):
        self.pv_rms.set_rms(rms, unit=units)
        self.pv_rms.set_pv(pv, unit=units)

    def set_strehl_ratio(self, strehl_ratio):
        self.strehl_ratio.set_value(str(strehl_ratio))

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