# -*- coding: utf-8 -*-
"""
.. note:: LEnsE - Institut d'Optique - version 1.0

.. moduleauthor:: Julien VILLEMEJANE (PRAG LEnsE) <julien.villemejane@institutoptique.fr>
Creation : march/2025
"""
import sys

from PyQt6 import sip
from lensepy import translate
from lensepy_app import *
from lensepy_app.appli import *
from lensepy_app.widgets import Surface2DView
from lensepy_app.widgets import Surface2D, Surface3D, Wavefront2D, Wavefront3D
from lensepy.utils.images import zoom_image_square, crop_square_radius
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
    'circled_energy',
    'surface_3D',
    'surface_3D_iso'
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
        self.colormap = colormap
        self.last_selection = translate('psf_and_slice')

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Main objects
        self.main_chart = QWidget()
        # Parameters zone
        self.parameters_widget = QWidget()
        self.parameters_layout = QHBoxLayout()
        self.parameters_widget.setLayout(self.parameters_layout)
        display_options_values_tr = [translate(x)
                                     for x in display_options_values]

        self.chart_combo = ComboBoxBloc(translate('main_results_view'),
                                             display_options_values_tr,
                                             parent=self.controller,
                                             default=False)
        self.parameters_layout.addWidget(self.chart_combo)
        self.chart_combo.setStyleSheet(STYLE_COMBOBOX[self.global_theme][self.global_mode])
        self.chart_combo.selection_changed.connect(self.handle_selection_changed)

        layout.addWidget(self.parameters_widget, 1)
        layout.addWidget(self.main_chart, 7)

    def update_data(self):
        self.handle_selection_changed(self.last_selection)

    def handle_selection_changed(self, value):
        print(f'handle_selection_changed: {value}')
        self.last_selection = value
        wavelength = float(self.controller.get_variables('wavelength')) * 1e-9
        N_size = self.controller.get_variables('psf_results')['psf'].shape[0]
        pad_factor = float(self.controller.get_variables('pad_factor'))
        f_number = float(self.controller.get_variables('f_number'))
        '''
        # Axis construction for PSF
        N_Phi = N_size / pad_factor  # pupil diameter in pixel
        '''
        '''From Matlab
        Ne = 512;
        %choix du zoom_psf
        %1 : Ne = 512 N_Phi 256
        %2 : Ne = 512 N_Phi 128
        N_Phi= Ne/(2^zoom_psf);
        Rapport_pupille_plan=Ne/N_Phi; %taille du cadre sur taille de la pupille
        Lambda = 632.8*1E-6 %en mm
        Rayon_image=Lambda*N_ouverture;
        x_image = 1e3 * (Rayon_image / Rapport_pupille_plan) * (-Ne / 2:+Ne / 2-1); %axe

        Autre source
        NA = f_number
        # 1. Pas d'échantillonnage de la PSF
        dx_um = lambda_um / (2 * NA * pad_factor)
        dx_lambda = 1 / (2 * NA * pad_factor)

        # 2. Axes de la PSF
        axis_psf_um = np.arange(-N_size//2, N_size//2) * dx_um
        axis_psf_lambda = np.arange(-N_size//2, N_size//2) * dx_lambda

        # 3. Axes de la pupille / FTM (si on veut le diamètre physique)
        # D_phys = (N_size / pad_factor) * delta_rho  # delta_rho vient de l'export Zygo
        axis_ftm_um = np.linspace(-D_phys/2, D_phys/2, N_size)
        '''
        '''
        image_radius = wavelength * f_number
        x_ax_surface = np.linspace(-N_size // 2, N_size // 2 - 1, N_size) * image_radius / pad_factor * 1e6  # um
        '''
        x_ax_surface = np.linspace(-N_size // 2, N_size // 2 - 1, N_size)
        # Process depending on top/bot and data to display
        if value == translate('psf_and_slice'):
            widget = self._display_psf_and_slice(x_ax_surface)
        elif value == translate('surface_3D_iso'):
            widget = self._display_surface_3D_iso()
        elif value == translate('surface_3D'):
            widget = self._display_surface_3D()
        elif value == translate('psf_only'):
            widget = self._display_psf_only(x_ax_surface)
        elif value == translate('psf_log'):
            widget = self._display_psf_log(x_ax_surface)
        elif value == translate('psf_slice'):
            widget = self._display_psf_slice(x_ax_surface, max=True)
        elif value == translate('ftm_and_slice'):
            # FOR FTM / CHANGE X AXIS !!
            widget = self._display_ftm_and_slice(x_ax_surface)
        elif value == translate('ftm_slice'):
            # FOR FTM / CHANGE X AXIS !!
            widget = self._display_ftm_slice(x_ax_surface)
        elif value == translate('ftm_only'):
            # FOR FTM / CHANGE X AXIS !!
            widget = self._display_ftm_only(x_ax_surface)
        elif value == translate('circled_energy'):
            # FOR CIRCLED / CHANGE X AXIS !!
            widget = self._display_circled_energy(x_ax_surface)
        else:
            widget = QWidget()
        self._replace_main_widget(widget)

    def _replace_main_widget(self, new_widget):
        layout = self.layout()

        if self.main_chart is not None and not sip.isdeleted(self.main_chart):
            # Remplace l'ancien widget par le nouveau dans le layout
            layout.replaceWidget(self.main_chart, new_widget)
            # Supprime proprement l'ancien widget de la mémoire
            self.main_chart.deleteLater()
        else:
            # Si aucun widget n'était présent, on l'ajoute simplement à l'index souhaité
            layout.addWidget(new_widget, 7)
        # Met à jour la référence
        self.main_chart = new_widget

    def _display_psf_and_slice(self, axis=None):
        psf = self.get_variables('psf_results')['psf']
        # Zoom In ?
        psf_c, size_z = zoom_image_square(psf, threshold=0.001)
        # Axis construction (with zoom)
        N_size = psf.shape[0]
        N_zoom = psf_c.shape[0]
        borne_x1 = (N_size - N_zoom) // 2
        borne_x2 = borne_x1 + N_zoom
        if axis is not None:
            x_axis = axis[borne_x1:borne_x2]
        else:
            x_axis = np.linspace(0, N_size-1, N_size)
        # Display
        widget = ImageCrossSections(parent=self.controller, cmap=self.colormap,
                                    title=translate('psf_and_slice_title'))
        widget.set_data(psf_c, max=True)
        widget.set_x_axis(x_axis, label=translate('x_axis_in_um'))
        widget.set_y_axis(x_axis, label=translate('x_axis_in_um'))
        return widget

    def _display_circled_energy(self, axis=None):
        circ_c, circ_p = self.get_variables('psf_results')['circled_energy']

        x_axis = np.linspace(0, len(circ_c)-1, len(circ_c))
        # Display
        widget = XYChartWidget(parent=self.controller, title=translate('circled_energy_title'))
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_um')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, [circ_c, circ_p], x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_psf_slice_label'),
                   translate('perfect_psf_slice_label')]
        widget.set_legend(legends)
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
        widget = XYChartWidget(parent=self.controller, title=translate('psf_slice_title'))
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_um')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, data, x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_psf_slice_label'),
                   translate('perfect_psf_slice_label')]
        widget.set_legend(legends)
        return widget

    def _display_psf_only(self, axis=None):
        # TO UPDATE
        psf = self.get_variables('psf_results')['psf']
        # Zoom In ?
        psf_c, size_z = zoom_image_square(psf, threshold=0.001)
        # Axis construction (with zoom)
        N_size = psf.shape[0]
        N_zoom = psf_c.shape[0]
        borne_x1 = (N_size - N_zoom) // 2
        borne_x2 = borne_x1 + N_zoom
        if axis is not None:
            x_axis = axis[borne_x1:borne_x2]
        else:
            x_axis = np.linspace(0, N_size-1, N_size)
        # Display
        widget = Wavefront2D(translate('psf_only_title'),
                             parent=self.controller, colormap=self.colormap)
        widget.set_x_label(translate('x_axis_in_um'))
        widget.set_y_label(translate('x_axis_in_um'))
        widget.set_data(psf_c, x_axis=x_axis, y_axis=x_axis)
        return widget

    def _display_psf_log(self, axis=None):
        psf = self.get_variables('psf_results')['psf']
        # Zoom In ?
        psf_c, size_z = zoom_image_square(psf, threshold=0.001)
        # Axis construction (with zoom)
        N_size = psf.shape[0]
        N_zoom = psf_c.shape[0]
        borne_x1 = (N_size - N_zoom) // 2
        borne_x2 = borne_x1 + N_zoom
        if axis is not None:
            x_axis = axis[borne_x1:borne_x2]
        else:
            x_axis = np.linspace(0, N_size-1, N_size)

        widget = Wavefront2D(translate('psf_only_title'),
                             parent=self.controller, colormap=self.colormap)
        widget.set_x_label(translate('x_axis_in_um'))
        widget.set_y_label(translate('x_axis_in_um'))
        widget.set_data(np.log(psf_c+0.01), x_axis=x_axis, y_axis=x_axis)
        return widget

    def _display_ftm_and_slice(self, axis=None):
        ftm = self.get_variables('psf_results')['ftm']
        widget = ImageCrossSections(parent=self.controller, cmap='gray',
                                    title=translate('ftm_and_slice_title'))
        widget.set_data(ftm)
        widget.set_color_map('gray')
        return widget

    def _display_ftm_only(self, axis=None):
        ftm = self.get_variables('psf_results')['ftm']
        widget = Wavefront2D(translate('ftm_only_title'),
                             parent=self.controller, colormap='gray')
        N_size = ftm.shape[0]
        if axis is not None:
            x_axis = axis
        else:
            x_axis = np.linspace(0, N_size-1, N_size)
        widget.set_x_label(translate('x_axis_in_freq'))
        widget.set_y_label(translate('x_axis_in_freq'))
        widget.set_data(ftm, x_axis=x_axis, y_axis=x_axis)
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
        widget = XYChartWidget(parent=self.controller, title=translate('ftm_slice_title'))
        widget.set_background(IMAGE_BG[self.global_theme])
        x_label = translate('x_axis_in_freq')
        widget.set_colors(['white', 'orange'])
        widget.set_data(x_axis, data, x_label=x_label, y_label=translate('y_axis_norm'))
        legends = [translate('real_ftm_slice_label'),
                   translate('perfect_ftm_slice_label')]
        widget.set_legend(legends)
        return widget

    def _display_surface_3D(self, axis=None):
        surface = self.get_variables('phase_results')['surface_corr']
        # Downsampling ?
        new_surface, _ = downsample_and_upscale(surface, 8)
        # Display
        widget = Wavefront3D(
                title=translate('unwrapped_3D_surface'),
                parent=self.controller,
                colormap=self.colormap,
                initial_distance=5
            )
        widget.set_data(new_surface)
        return widget

    def _display_surface_3D_iso(self, axis=None):
        surface = self.get_variables('phase_results')['surface_corr']
        # Downsampling ?
        new_surface, _ = downsample_and_upscale(surface, 8)
        # Display
        widget = Surface3D(
                title=translate('unwrapped_3D_surface'),
                parent=self.controller,
                colormap=self.colormap,
                distance=5,
                n_contours=5,
                cbar_title=translate('phase_z_label'),
            )
        widget.set_data(new_surface)
        return widget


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