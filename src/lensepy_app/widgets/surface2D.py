import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtGui, QtWidgets
from lensepy_app.appli._app.main_view import ModuleWidget


class Surface2D(ModuleWidget):
    def __init__(
            self,
            title="Carte 2D",
            x_label="Axe X",
            y_label="Axe Y",
            cbar_title="Amplitude",
            colormap="viridis",
            n_contours=10,
            background="#1e1e1e",
            parent=None,
    ):
        super().__init__(parent=parent)
        self._colormap = pg.colormap.get(colormap)
        self._n_contours = n_contours
        self._z_min = 0.0
        self._z_max = 1.0
        self._x = None
        self._y = None
        self._Z = None
        self._contour_items = []
        self._contour_color = (255, 255, 255, 190)

        # --- Layout principal ---
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        # Titre principal
        self.title_label = QtWidgets.QLabel(title)
        self.title_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        font = QtGui.QFont()
        font.setPointSize(13)
        font.setBold(True)
        self.title_label.setFont(font)
        main_layout.addWidget(self.title_label)

        # Zone horizontale : Graphique 2D à gauche + Colorbar 2D à droite
        content_layout = QtWidgets.QHBoxLayout()
        content_layout.setSpacing(4)
        main_layout.addLayout(content_layout, stretch=1)

        # --- Vue 2D ---
        self.plot_widget = pg.PlotWidget()
        self.plot_item = self.plot_widget.getPlotItem()
        self.plot_item.setAspectLocked(True)
        self.plot_item.showGrid(x=True, y=True, alpha=0.25)
        self.plot_item.setLabel("bottom", x_label)
        self.plot_item.setLabel("left", y_label)
        content_layout.addWidget(self.plot_widget, stretch=4)

        # Image 2D (heatmap)
        self.image_item = pg.ImageItem()
        self.image_item.setColorMap(self._colormap)
        self.plot_item.addItem(self.image_item)

        # --- Panneau latéral pour la Colorbar ---
        self.cbar_widget = pg.GraphicsLayoutWidget()
        self.cbar_widget.setFixedWidth(105)
        content_layout.addWidget(self.cbar_widget, stretch=0)

        self.colorbar = pg.ColorBarItem(
            values=(0.0, 1.0),
            colorMap=self._colormap,
            label=cbar_title,
            interactive=False,
        )
        self.cbar_widget.addItem(self.colorbar)

        self.set_background(background)

    def set_background(self, color):
        qcolor = pg.mkColor(color)
        hex_color = qcolor.name()

        luminance = 0.299 * qcolor.red() + 0.587 * qcolor.green() + 0.114 * qcolor.blue()
        is_light = luminance > 128
        fg_color = "#111111" if is_light else "#f0f0f0"

        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QtGui.QPalette.ColorRole.Window, qcolor)
        self.setPalette(palette)
        self.title_label.setStyleSheet(f"color: {fg_color}; background-color: {hex_color};")

        self.plot_widget.setBackground(qcolor)
        for ax_name in ("bottom", "left", "top", "right"):
            ax = self.plot_item.getAxis(ax_name)
            ax.setPen(fg_color)
            ax.setTextPen(fg_color)
            ax.label.setDefaultTextColor(pg.mkColor(fg_color))

        self.cbar_widget.setBackground(qcolor)
        cbar_axis = self.colorbar.getAxis("right")
        cbar_axis.setPen(fg_color)
        cbar_axis.setTextPen(fg_color)
        cbar_axis.label.setDefaultTextColor(pg.mkColor(fg_color))

    def set_data(self, Z, auto_range=True, x_axis=None, y_axis=None):
        """Met à jour la carte 2D et recalcule les courbes de niveau proprement."""
        if x_axis is None or y_axis is None:
            self._x = np.linspace(-1, 1, Z.shape[1])
            self._y = np.linspace(-1, 1, Z.shape[0])
        else:
            self._x = np.asarray(x_axis, dtype=np.float32)
            self._y = np.asarray(y_axis, dtype=np.float32)

        self._Z = np.asarray(Z, dtype=np.float32)

        from scipy.ndimage import gaussian_filter
        self._Z = gaussian_filter(self._Z, sigma=1.5)

        x_min, x_max = float(self._x[0]), float(self._x[-1])
        y_min, y_max = float(self._y[0]), float(self._y[-1])

        rect = QtCore.QRectF(x_min, y_min, x_max - x_min, y_max - y_min)

        self.image_item.setImage(self._Z, autoLevels=False)
        self.image_item.setRect(rect)

        if auto_range:
            self._z_min = float(np.nanmin(self._Z))
            self._z_max = float(np.nanmax(self._Z))
            self.colorbar.setLevels((self._z_min, self._z_max))

        self.image_item.setLevels((self._z_min, self._z_max))
        self._update_contours()

    def set_title(self, title: str):
        self.title_label.setText(title)

    def set_colorbar_title(self, title: str):
        self.colorbar.setLabel("right", text=title)

    def set_color_range(self, vmin: float, vmax: float):
        self._z_min = float(vmin)
        self._z_max = float(vmax)
        self.colorbar.setLevels((self._z_min, self._z_max))
        self.image_item.setLevels((self._z_min, self._z_max))

    def set_axis_labels(self, x_label=None, y_label=None):
        if x_label is not None:
            self.plot_item.setLabel("bottom", x_label)
        if y_label is not None:
            self.plot_item.setLabel("left", y_label)

    def set_n_contours(self, n_contours: int):
        self._n_contours = max(0, int(n_contours))
        if self._Z is not None:
            self._update_contours()

    def _update_contours(self):
        """Génère les isolignes en utilisant scikit-image pour un rendu propre et sans artéfacts."""
        for item in self._contour_items:
            self.plot_item.removeItem(item)
        self._contour_items.clear()

        if self._Z is None or self._n_contours <= 0:
            return

        z_min, z_max = float(np.nanmin(self._Z)), float(np.nanmax(self._Z))
        if np.isclose(z_min, z_max):
            return

        levels = np.linspace(z_min, z_max, self._n_contours + 2)[1:-1]
        pen = pg.mkPen(color=self._contour_color, width=1.2)

        try:
            from skimage.measure import find_contours
        except ImportError:
            print("Avertissement : scikit-image n'est pas installé. Les isocontours sont désactivés.")
            return

        for level in levels:
            # find_contours renvoie une liste de contours (chemins de coordonnées d'indices de matrice)
            contours = find_contours(self._Z, level)
            for contour in contours:
                # contour[:, 0] = indices de lignes (axe Y), contour[:, 1] = indices de colonnes (axe X)
                row_idxs = contour[:, 0]
                col_idxs = contour[:, 1]

                # Conversion robuste des indices de pixels vers les coordonnées physiques réelles (x, y)
                x_coords = np.interp(col_idxs, np.arange(len(self._x)), self._x)
                y_coords = np.interp(row_idxs, np.arange(len(self._y)), self._y)

                curve = pg.PlotCurveItem(x_coords, y_coords, pen=pen)
                curve.setZValue(10)
                self.plot_item.addItem(curve)
                self._contour_items.append(curve)


if __name__ == "__main__":
    app = pg.mkQApp("Test Wavefront2D")

    n = 120
    x = np.linspace(-8, 8, n)
    y = np.linspace(-8, 8, n)
    X, Y = np.meshgrid(x, y, indexing="ij")
    R = np.hypot(X, Y) + 1e-6
    Z = 3.5 * np.sin(R) / R + 0.04 * (X ** 2 - Y ** 2)

    widget = Surface2D(
        title="Carte de phase 2D",
        x_label="X (mm)",
        y_label="Y (mm)",
        cbar_title="Défaut (µm)",
        colormap="viridis",
        n_contours=12,
        background="#181c24",
    )
    widget.resize(850, 720)

    widget.set_data(Z, x_axis=x, y_axis=y)

    widget.set_title("Front d'onde mesuré - Pupille 16 mm (2D)")
    widget.set_colorbar_title("OPD (waves)")
    widget.set_color_range(-1.5, 3.0)
    widget.set_n_contours(8)
    widget.set_background("#20242c")

    widget.show()
    app.exec()