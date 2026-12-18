__all__ = ["ZygoAberrationsController"]

from PyQt6.QtCore import QThread
from lensepy.optics.zygo.phase import process_statistics_surface
from lensepy_app.appli._app.template_controller import TemplateController, Worker

from lensepy_app.modules.optics.zygo.aberrations.aberrations_view import *
from lensepy_app.modules.optics.zygo.aberrations.aberrations_coeff_view import *
from lensepy_app.modules.optics.zygo.aberrations.aberrations_surface_view import *
from lensepy.utils.images import zoom_image_square, crop_square_radius
from lensepy.images.conversion import find_mask_limits, crop_images
from lensepy_app.modules.optics.zygo.aberrations.aberrations_params_view import ParamsView
from .aberrations_models import *
from .aberrations_view import MainGraphView
from lensepy_app import *


class ZygoAberrationsController(TemplateController):
    """

    """

    def __init__(self, parent=None, nb_coeff=36):
        """

        """
        super().__init__(parent)
        self.manager = parent
        self.psf_processing = False
        self.psf_processed = False
        self.psf_update_pending = False

        '''
        TO DELETE
        '''
        file_path = '../../../../lensepy-data/optics/zygo/test4.mat'
        file_path = '../lensepy-data/optics/zygo/test6_f150.mat'
        data_set = DataSet()
        data_set.load_images_set_from_file(file_path)
        data_set.load_masks_from_file(file_path)
        self.manager.variables['dataset'] = data_set
        '''
        END DELETE
        '''

        self.nb_coeff = nb_coeff
        self.data_set : DataSet = self.get_variables('dataset')
        self.number_of_repetition = 1
        self.phase = None
        self.zernike_coeffs = None
        self.colormap_2D = 'plasma'
        self.colormap_2D_psf = 'magma'
        self.tilt = False
        self.focus = False
        self.params_window = ParamsView(parent=self)
        self.coeffs_window = CoefficientsValueView(parent=self)
        self.wavefront_disp = None
        self.top_right_disp = translate('psf_and_slice')
        self.bot_right_disp = ''
        # Threads
        self.thread = QThread()
        self.worker = None
        self.manager.variables['pad_factor'] = self.params_window.get_padding_value()

        # Graphical layout
        self.top_left = AnalysisInProgressView(parent=self)
        self.bot_left = QWidget()
        self.bot_right = QWidget()
        self.top_right = MainGraphView(parent=self)
        self.bot_zernike = QWidget()

        ##
        # TEST
        ##
        self.option_menu = QWidget()
        self.option_menu.setStyleSheet('background:white;')
        self.option_menu.setMinimumHeight(300)
        label_test = QLabel('BONJOUR')
        label_test.setStyleSheet('color:blue;')
        layout = QVBoxLayout()
        layout.addWidget(label_test)
        self.option_menu.setLayout(layout)
        ##
        # FIN TEST
        ##

        # Signals
        self.params_window.window_closed.connect(self.handle_params_window_closed)
        self.coeffs_window.window_closed.connect(self.handle_coeffs_window_closed)

        # Start surface processing
        if self.get_variables('phase_results') is None:
            self.process_surface()
        else:
            results = self.get_variables('phase_results')
            self.display_results(results, first=False)
            self.process_PSF()

        # Set F_number / WL to 0 (get real values after second results window displayed)
        self.set_variables('wavelength', 0)
        self.set_variables('f_number', 0)

    def init_view(self):
        super().init_view()

    def _start_psf_if_needed(self):
        if self.psf_processing:
            return
        if not self.psf_update_pending:
            return
        self.psf_update_pending = False
        self.process_PSF()

    def process_surface(self):
        self.thread = QThread()
        self.worker = ProcessDataWorker(self.manager, self.nb_coeff)
        # Déplacement du worker dans le thread
        self.worker.moveToThread(self.thread)
        # Démarrage du traitement
        self.thread.started.connect(self.worker.run)
        # Progression
        self.worker.progress.connect(
            self.update_progress
        )
        # End of processes
        self.worker.finished.connect(
            self.display_results
        )
        # Errors management
        self.worker.error.connect(
            self.worker_calculation_error
        )
        # Arrêt propre du thread
        self.worker.finished.connect(
            self.thread.quit
        )
        self.worker.error.connect(
            self.thread.quit
        )
        self.worker.finished.connect(
            self.worker.deleteLater
        )
        self.worker.error.connect(
            self.worker.deleteLater
        )
        self.thread.finished.connect(
            self.thread.deleteLater
        )
        self.thread.finished.connect(
            self.process_PSF
        )
        self.thread.start()

    def process_PSF(self):
        if self.psf_processing:
            return
        self.psf_processing = True
        self.thread = QThread()
        self.worker = ProcessPSFWorker(self.manager)
        # Déplacement du worker dans le thread
        self.worker.moveToThread(self.thread)
        # Démarrage du traitement
        self.thread.started.connect(self.worker.run)
        # Progression
        self.worker.progress.connect(self.update_progress_psf)
        # End of processes
        self.worker.finished.connect(self.display_results_psf)
        # Errors management
        self.worker.error.connect(self.worker_calculation_error)
        # Arrêt propre du thread
        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.error.connect(self.worker.deleteLater)
        self.thread.finished.connect(self._on_psf_thread_finished)
        self.thread.finished.connect(
            self.thread.deleteLater
        )
        self.thread.start()

    def _on_psf_thread_finished(self):
        self.psf_processing = False
        self._start_psf_if_needed()

    def update_progress(self, step):
        pass
        # Update progression bar

    def update_progress_psf(self, step):
        pass
        # Update progression bar
        #self.top_left.set_visible(step, value=False)

    def display_results(self, results, first=True):
        self.set_variables('phase_results', results)
        self.set_variables('phase', results['phase'])
        ## Update Local Variables / Results
        self.zernike_coeffs = results['zernike_coeffs']
        self.params_window.set_phase(self.get_variables('phase'))

        if first:
            self.top_left.deleteLater()
            self._replace_top_left_widget(SurfaceOptionsView(parent=self))
            self._replace_bot_left_widget(SecondResultsWidget(parent=self))
            self._replace_bot_right_widget(QWidget())
            self._replace_zernike_widget(CoefficientsView(parent=self, number=self.nb_coeff))
            self.bot_left.selection_changed.connect(self.handle_results_selection_changed)
            self.update()
        else:
            self.top_left = SurfaceOptionsView(parent=self)
            self.bot_left = SecondResultsWidget(parent=self)
            self.bot_zernike = CoefficientsView(parent=self, number=self.nb_coeff)
            self.update()

        self.bot_zernike.set_enabled(False)

        self.set_variables('wavelength', self.bot_left.get_wavelength())
        self.set_variables('f_number', self.bot_left.get_f_number())

        # Signals
        self.bot_zernike.tilt_changed.connect(self.handle_tilt_changed)
        self.bot_zernike.focus_changed.connect(self.handle_focus_changed)
        self.bot_zernike.params_windowed.connect(self.handle_params_windowed)
        self.bot_zernike.coeffs_windowed.connect(self.handle_coeffs_windowed)
        self.bot_zernike.correction_changed.connect(self.handle_correction_changed)

        ## Interferogram
        image1 = self.data_set.get_image_from_set(1, 1)
        mask = self.data_set.get_global_mask()  # TO CHANGE WITH AUTO MASK
        top_left, bottom_right = find_mask_limits(mask)
        height, width = bottom_right[1] - top_left[1], bottom_right[0] - top_left[0]
        pos_x, pos_y = top_left[1], top_left[0]
        image1_crop = crop_images([image1], (height, width), (pos_x, pos_y))[0]
        mask_crop = crop_images([mask], (height, width), (pos_x, pos_y))[0]
        self.top_left.set_interfero(image1_crop * mask_crop)

        # Process correction - new wavefront
        self._process_correction_coeff()
        # Display wavefront
        self.top_left.set_surface(self.wavefront_disp)
        pv, rms = process_statistics_surface(self.wavefront_disp)
        self.bot_left.update_results(pv, rms, units=LAMBDA)

        ## Zernike Coefficients
        coeffs = self.zernike_coeffs.get_coeffs()
        self.bot_zernike.set_coeffs(coeffs)

    def display_results_psf(self, results):
        self.psf_processing = False
        self.set_variables('psf_results', results)
        ## Display
        self.processing(False)
        #self._replace_top_right_widget(MainGraphView(parent=self))
        self.bot_zernike.set_enabled(True)
        self.top_right.update_data()
        self.bot_left.update_data()
        self.bot_left.update()


    def init_view(self):
        super().init_view()

    def processing(self, value=True):
        # BLOCK INTERFACE - Especially PSF/FTM display
        #self.top_left.set_visible(0, value=not value)
        self.bot_zernike.set_enabled(not value)

    def handle_results_selection_changed(self, value):
        results = self.manager.variables['psf_results']
        pv, rms = process_statistics_surface(self.wavefront_disp)
        self.bot_left.update_results(pv, rms, units=LAMBDA)
        strehl_ratio = results['strehl']
        self.bot_left.update_results(strehl=strehl_ratio)
        self.bot_left.update()

    def handle_right_selection_changed(self, index, value):
        pass

    def handle_tilt_changed(self, value):
        self.tilt = value
        self._process_correction_coeff()

    def handle_focus_changed(self, value):
        self.focus = value
        self._process_correction_coeff()

    def handle_params_windowed(self, value):
        if value:
            self.params_window.show()

    def handle_params_window_closed(self, value):
        if isinstance(self.bot_zernike, CoefficientsView):
            self.bot_zernike.reactivate_params_button()
        # Restart process of PSF
        if value:
            self.processing()
            # Process new PSF
            self.psf_update_pending = True
            self._start_psf_if_needed()

    def handle_coeffs_windowed(self, value):
        if value:
            self.coeffs_window.show()
            self.coeffs_window.set_coeffs(self.zernike_coeffs.get_coeffs())

    def handle_coeffs_window_closed(self):
        if isinstance(self.bot_zernike, CoefficientsView):
            self.bot_zernike.reactivate_coeffs_button()

    def _process_correction_coeff(self, coeffs=None):
        coeff_list = []
        coeff_list.append(0)
        if self.tilt:
            coeff_list.append(1)
            coeff_list.append(2)
        if self.focus:
            coeff_list.append(3)

        if coeffs is not None:
            _, corrected_phase = self.zernike_coeffs.process_surface_correction_by_coeff(coeffs)
            self.wavefront_disp = corrected_phase
        else:
            _, unwrapped_phase = self.zernike_coeffs.process_surface_correction_by_coeff(coeff_list)
            self.wavefront_disp = unwrapped_phase
        phase_results = self.get_variables('phase_results')
        phase_results['surface_corr'] = self.wavefront_disp
        self.set_variables('phase_results', phase_results)

    def handle_correction_changed(self, coeffs):
        self.processing()
        # Process correction - new wavefront
        self._process_correction_coeff(coeffs)
        # Display Wavefront
        pv, rms = process_statistics_surface(self.wavefront_disp)
        self.top_left.set_surface(self.wavefront_disp)
        self.bot_left.update_results(pv, rms, units=LAMBDA)
        # Process new PSF
        self.psf_update_pending = True
        self._start_psf_if_needed()
        self.bot_left.update()

    def handle_wavelength_changed(self, value):
        self.manager.variables['wavelength'] = value

    def cleanup(self):
        self.params_window.deleteLater()
        self.coeffs_window.deleteLater()




class ProcessDataWorker(Worker):

    def __init__(self, parent, nb_coeff):
        super().__init__()
        self.manager = parent # Manager
        self.nb_coeff = nb_coeff
        self.data_set = self.manager.variables['dataset']
        self.phase = None
        self.surface, self.mask = None, None
        self.mask_center, self.mask_radius = None, None
        self.zernike_coeffs = None

    def run(self):
        try:
            for i in range(4):
                self.process_step(i+1)
                self.emit_progress(i+1)

            # Result
            ## Create all data then send in a dict ??
            results = {
                'mask_center': self.mask_center,
                'mask_radius': self.mask_radius,
                'surface': self.surface,
                'mask': self.mask,
                'phase': self.phase,
                'zernike_coeffs': self.zernike_coeffs
            }
            self.finished.emit(results)

        except Exception as e:
            self.error.emit(e)

    def process_step(self, index):
        match index:
            case 1:
                ## GET PHASE
                if self.get_variables('phase') is None:
                    self.phase = PhaseModel(data_set=self.data_set)
                    self.set_variables('phase', self.phase)
                else:
                    self.phase = self.get_variables('phase')
                return
            case 2:
                ## PROCESS AUTO-MASK
                self.mask_center, self.mask_radius = get_auto_mask(dataset=self.data_set)
                #> TO DO : apply mask
                return
            case 3:
                ## PROCESS PHASE
                self.phase.process_data()
                self.surface, self.mask = self.phase.process_unwrapped_phase()
                return
            case 4:
                ## PROCESS ZERNIKE
                self.zernike_coeffs = Zernike(self.phase)
                self.zernike_coeffs.process_zernike_coefficient(0)
                for k in range(self.nb_coeff + 1):
                    self.zernike_coeffs.process_zernike_coefficient(k)
                return

    def get_variables(self, index):
        if index in self.manager.variables:
            return self.manager.variables[index]
        else:
            return None

    def set_variables(self, index, value):
        self.manager.variables[index] = value


class ProcessPSFWorker(Worker):

    def __init__(self, parent):
        super().__init__()
        self.manager = parent
        self.phase = None
        self.surface, self.mask = None, None
        self.psf_model = None
        self.psf = None
        self.psf_perfect = None
        self.surface_pad = None
        self.mask_pad = None
        self.center_x = 0
        self.pad_factor = self.manager.controller.get_variables('pad_factor')
        self.ftm = None
        self.ftm_perfect = None
        self.circled_energy = None
        self.circled_energy_perfect = None
        self.strehl_ratio = 1

    def run(self):
        try:
            for i in range(3):
                self.process_step(i+1)
                self.emit_progress(i+1)

            # Result
            ## Create all data then send in a dict ??
            results = {
                'new_surface': self.surface_pad,
                'psf_model': self.psf_model,
                'psf': self.psf,
                'psf_perfect': self.psf_perfect,
                'ftm': self.ftm,
                'ftm_perfect': self.ftm_perfect,
                'strehl': np.round(self.strehl_ratio, 6),
                'circled_energy': self.circled_energy,
                'circled_energy_perfect': self.circled_energy_perfect
            }
            self.finished.emit(results)

        except Exception as e:
            self.error.emit(e)

    def process_step(self, index):
        match index:
            case 1:
                ## GET PHASE
                # Corrected phase :
                wavefront = self.manager.controller.wavefront_disp
                self.phase = self.get_variables('phase')
                if wavefront is not None:
                    surface, size_s = wavefront, wavefront.shape[0]
                else:
                    surface, size_s = self.phase.get_surface()
                mask = self.phase.get_mask()
                ## PROCESS PSF
                self.psf_model = PSFModel(wavefront=surface, mask=mask)
                self.psf, self.psf_perfect, self.center_x, self.pad_factor = (
                    self.psf_model.get_psf_new(normalized=True,
                                            pad_factor=self.pad_factor))
                self.surface_pad, no_val, self.mask_pad = self.psf_model.get_new_surface()
                return
            case 2:
                ## PROCESS FTM
                self.ftm, self.ftm_perfect = self.psf_model.get_ftm(normalized=True)
                self.strehl_ratio = self.psf_model.get_strehl_ratio()
                # line_slice = self.center_x // self.pad_factor
                return
            case 3:
                ## PROCESS CIRCLED ENERGY - TO DO
                self.circled_energy, self.circled_energy_perfect = self.psf_model.get_circled_energy()
                return

    def get_variables(self, index):
        if index in self.manager.variables:
            return self.manager.variables[index]
        else:
            return None

    def set_variables(self, index, value):
        self.manager.variables[index] = value