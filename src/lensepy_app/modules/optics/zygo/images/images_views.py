from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QMessageBox, QHBoxLayout
from lensepy import translate
from lensepy_app import *
from lensepy_app.appli import *


class ImagesOpeningWidget(ModuleWidget):
    """
    Widget to display image opening options.
    """

    image_opened = pyqtSignal(str)
    image_png_saving = pyqtSignal(str)
    image_mat_saving = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.controller = parent

        layout = QVBoxLayout()
        layout.addWidget(make_hline())

        label = QLabel(translate('image_opening_dialog'))
        label.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        layout.addWidget(make_hline())

        self.open_button = QPushButton(translate('image_opening_button'))
        self.open_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
        self.open_button.setFixedHeight(BUTTON_HEIGHT[self.global_theme][self.global_mode])
        self.open_button.clicked.connect(self.handle_opening)
        layout.addWidget(self.open_button)
        layout.addStretch()

        self.save_png_button = QPushButton(translate('image_saving_png_button'))
        self.save_png_button.setStyleSheet(DISABLED_BUTTON[self.global_theme][self.global_mode])
        self.save_png_button.setEnabled(False)
        self.save_png_button.setFixedHeight(OPTIONS_BUTTON_HEIGHT[self.global_theme][self.global_mode])
        self.save_png_button.clicked.connect(self.handle_saving_png)
        layout.addWidget(self.save_png_button)
        layout.addStretch()

        self.save_mat_button = QPushButton(translate('image_saving_mat_button'))
        self.save_mat_button.setStyleSheet(DISABLED_BUTTON[self.global_theme][self.global_mode])
        self.save_mat_button.setEnabled(False)
        self.save_mat_button.setFixedHeight(OPTIONS_BUTTON_HEIGHT[self.global_theme][self.global_mode])
        self.save_mat_button.clicked.connect(self.handle_saving_mat)
        layout.addWidget(self.save_mat_button)

        layout.addStretch()
        self.setLayout(layout)

    def handle_saving_png(self):
        file_dialog = QFileDialog()
        # default dir ?
        default_dir = self.controller.get_config('img_dir') or None
        # dialog box
        file_path, _ = file_dialog.getSaveFileName(self, translate('dialog_save_png_image'),
                                                   default_dir, "Images (*.png)")
        if file_path != '':
            self.image_png_saving.emit(file_path)
        else:
            dlg = QMessageBox(self)
            dlg.setStyleSheet(MESSAGE_BOX[self.global_theme])
            dlg.setWindowTitle("Warning - No File Saved")
            dlg.setText("No Image File was saved...")
            dlg.setStandardButtons(
                QMessageBox.StandardButton.Ok
            )
            dlg.setIcon(QMessageBox.Icon.Warning)
            button = dlg.exec()
            return

    def handle_saving_mat(self):
        file_dialog = QFileDialog()
        # default dir ?
        default_dir = self.controller.get_config('img_dir') or None
        # dialog box
        file_path, _ = file_dialog.getSaveFileName(self, translate('dialog_save_png_image'),
                                                   default_dir, "MAT File (*.mat)")
        if file_path != '':
            self.image_mat_saving.emit(file_path)
        else:
            dlg = QMessageBox(self)
            dlg.setStyleSheet(MESSAGE_BOX[self.global_theme])
            dlg.setWindowTitle("Warning - No File Saved")
            dlg.setText("No MAT File was saved...")
            dlg.setStandardButtons(
                QMessageBox.StandardButton.Ok
            )
            dlg.setIcon(QMessageBox.Icon.Warning)
            button = dlg.exec()
            return

    def handle_opening(self):
        sender = self.sender()
        if sender == self.open_button:
            self.open_button.setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])
            # Check if for a default directory for images.
            module_path = self.controller.manager.xml_app.get_parameter_xml('img_dir')
            image_filepath = self.open_image(module_path)
            if image_filepath is not None:
                self.image_opened.emit(image_filepath)
                self.open_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
                self.save_png_button.setEnabled(True)
                self.save_png_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
                self.save_mat_button.setEnabled(True)
                self.save_mat_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])

    def open_image(self, default_dir: str = '') -> str:
        """
        Open an image from a file.
        :return:    Filepath of the file.
        """
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, translate('dialog_open_image'),
                                                   default_dir, "Zygo Images (*.mat)")
        if file_path != '':
            return file_path
        else:
            dlg = QMessageBox(self)
            dlg.setStyleSheet(MESSAGE_BOX[self.global_theme])
            dlg.setWindowTitle("Warning - No File Loaded")
            dlg.setText("No Image File was loaded...")
            dlg.setStandardButtons(
                QMessageBox.StandardButton.Ok
            )
            dlg.setIcon(QMessageBox.Icon.Warning)
            button = dlg.exec()
            self.open_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
            return None

    def set_enabled(self, value = True):
        if value:
            self.save_mat_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
            self.save_png_button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
        else:
            self.save_mat_button.setStyleSheet(DISABLED_BUTTON[self.global_theme][self.global_mode])
            self.save_png_button.setStyleSheet(DISABLED_BUTTON[self.global_theme][self.global_mode])
        self.save_mat_button.setEnabled(value)
        self.save_png_button.setEnabled(value)


class ImagesChoiceView(ModuleWidget):
    """Images Choice."""

    images_changed = pyqtSignal(int, int)   # Image index, Set index
    masks_changed = pyqtSignal(int, int, int)   # Image index, Set index, mask index

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.controller = parent
        self.data_set = None

        # valeurs par défaut safe
        self.number_of_images_per_set = 0
        self.sets_of_images_number = 0
        self.selected_set = 1
        self.selected_image = 1

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # ---- Title ----
        self.label_images_choice_title = QLabel(translate("label_images_choice_title"))
        self.label_images_choice_title.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        self.label_images_choice_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ---- Labels ----
        self.label_set_of_images = QLabel(translate('no_data_loaded'))
        self.label_set_of_images.setStyleSheet(STYLE_H3[self.global_theme][self.global_mode])
        self.label_set_of_images.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label_status_images = QLabel(translate('no_image_loaded'))
        self.label_status_images.setStyleSheet(STYLE_H3[self.global_theme][self.global_mode])
        self.label_status_images.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label_status_masks = QLabel(translate('no_mask_loaded'))
        self.label_status_masks.setStyleSheet(STYLE_H3[self.global_theme][self.global_mode])
        self.label_status_masks.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ---- Images widget ----
        self.images_select_widget = QWidget()
        self.layout_images = QHBoxLayout()
        self.images_select_widget.setLayout(self.layout_images)
        self.images_button_select = []

        # ---- Masks widget ----
        self.masks_select_widget = QWidget()
        self.layout_masks = QHBoxLayout()
        self.masks_select_widget.setLayout(self.layout_masks)
        self.masks_button_select = []

        # ---- Sets widget ----
        self.sets_of_images_widget = QWidget()
        self.layout_set = QHBoxLayout()
        self.sets_of_images_widget.setLayout(self.layout_set)
        self.sets_button_list = []

        # ---- Layout ----
        self.layout.addWidget(make_hline())
        self.layout.addWidget(self.label_images_choice_title)
        self.layout.addWidget(make_hline())
        self.layout.addWidget(self.label_set_of_images)
        self.layout.addWidget(self.sets_of_images_widget)
        self.layout.addWidget(make_hline())
        self.layout.addWidget(self.label_status_images)
        self.layout.addWidget(self.images_select_widget)
        self.layout.addWidget(make_hline())
        self.layout.addWidget(self.label_status_masks)
        self.layout.addWidget(self.masks_select_widget)
        self.layout.addWidget(make_hline())

    def update_dataset(self, data_set):
        """Call this when dataset becomes available."""
        self.data_set = data_set
        # Init values
        self.number_of_images_per_set = self.data_set.set_size
        self.sets_of_images_number = self.data_set.images_sets.get_number_of_sets()
        self.selected_set = 1

        self.build_sets_buttons()
        self.build_images_buttons()
        self.build_masks_buttons()
        self.set_images_status(1)
        self.set_masks_status(0)

    # =========================================================
    def reset_view(self):
        """UI when no dataset"""
        self.label_set_of_images.setText(translate('no_data_loaded'))
        self.label_status_images.setText(translate('no_image_loaded'))
        self.label_status_masks.setText(translate('no_mask_loaded'))

        self.clear_layout(self.layout_images)
        self.clear_layout(self.layout_masks)
        self.clear_layout(self.layout_set)

    # =========================================================
    def build_images_buttons(self):
        self.clear_layout(self.layout_images)
        self.images_button_select = []

        for i in range(self.number_of_images_per_set):
            button = QPushButton(str(i + 1))
            button.setFixedWidth(40)
            button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
            button.clicked.connect(self.handle_display_image)
            self.images_button_select.append(button)
            self.layout_images.addWidget(button)

    def build_sets_buttons(self):
        self.clear_layout(self.layout_set)
        self.sets_button_list = []

        if self.sets_of_images_number <= 1:
            self.label_set_of_images.setText("1 set")
            return

        self.label_set_of_images.setText(f"{self.sets_of_images_number} sets")

        for i in range(self.sets_of_images_number):
            button = QPushButton(f"S{i + 1}")
            button.setFixedWidth(40)
            button.setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode]
                                 if i == 0 else
                                 INACTIVATED_BUTTON[self.global_theme][self.global_mode])
            button.clicked.connect(self.select_set)
            self.sets_button_list.append(button)
            self.layout_set.addWidget(button)

    def build_masks_buttons(self):
        self.clear_layout(self.layout_masks)
        self.masks_button_select = []

        if not self.data_set.has_mask():
            self.label_status_masks.setText(translate('no_mask_loaded'))
            return

        number = self.data_set.masks_sets.get_masks_number()
        self.label_status_masks.setText(f'{number} {translate("mask_s_title")}')

        for i in range(number + 1):
            if i == 0:
                button = QPushButton('OFF')
            else:
                button = QPushButton(str(i))
            button.setFixedWidth(40)
            button.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])
            button.clicked.connect(self.handle_display_mask)
            self.masks_button_select.append(button)
            self.layout_masks.addWidget(button)

    # =========================================================
    def set_images_status(self, index: int = 1):
        if not self.data_set:
            self.label_status_images.setText(translate('no_image_loaded'))
            return
        self.label_status_images.setText(translate('image_displayed'))

        if self.images_button_select:
            self.images_button_select[index - 1].setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])

    def set_masks_status(self, index: int = 0):
        if not self.data_set.has_mask():
            self.label_status_masks.setText(translate('no_mask_loaded'))
            return
        number = self.data_set.masks_sets.get_masks_number()
        self.label_status_masks.setText(f'{number} {translate("mask_s_title")}')

        self.masks_button_select[index].setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])


    # =========================================================
    def handle_display_image(self, event):
        if not self.data_set:
            return

        try:
            self.inactivate_buttons_image()
            sender = self.sender()
            sender.setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])

            for i in range(self.number_of_images_per_set):
                if sender == self.images_button_select[i]:
                    self.selected_image = i + 1
                    self.images_changed.emit(i + 1, self.selected_set)
        except Exception as e:
            print(f"display : {e}")

    def handle_display_mask(self, event):
        if not self.data_set:
            return

        try:
            self.inactivate_buttons_mask()
            sender = self.sender()
            sender.setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])

            mask_number = self.data_set.masks_sets.get_masks_number()
            for i in range(mask_number + 1):
                if sender == self.masks_button_select[i]:
                    self.masks_changed.emit(self.selected_image, self.selected_set, i)

        except Exception as e:
            print(f"display_masks : {e}")

    # =========================================================
    def inactivate_buttons_image(self):
        for btn in self.images_button_select:
            btn.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])

    def inactivate_buttons_mask(self):
        for btn in self.masks_button_select:
            btn.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])

    def select_set(self):
        sender = self.sender()

        for i, btn in enumerate(self.sets_button_list):
            if btn == sender:
                self.selected_set = i + 1
                btn.setStyleSheet(ACTIVATED_BUTTON[self.global_theme][self.global_mode])
            else:
                btn.setStyleSheet(INACTIVATED_BUTTON[self.global_theme][self.global_mode])

    # =========================================================
    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()