import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from pyqtgraph.Qt import QtCore, QtGui, QtWidgets
from lensepy_app.appli._app.main_view import ModuleWidget


class Surface3D(ModuleWidget):

    def __init__(
        self,
        title="Surface 3D",
        x_label="Axe X",
        y_label="Axe Y",
        z_label="Phase",
        cbar_title="Amplitude",
        colormap="viridis",
        n_contours=10,
        background="#1e1e1e",
        distance=10,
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
        self._axis_labels = []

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

        # Zone horizontale : Vue 3D à gauche + Colorbar 2D à droite
        content_layout = QtWidgets.QHBoxLayout()
        content_layout.setSpacing(4)
        main_layout.addLayout(content_layout, stretch=1)

        # --- Vue 3D ---
        self.view = gl.GLViewWidget()
        self.view.setCameraPosition(distance=distance, elevation=32, azimuth=45)
        content_layout.addWidget(self.view, stretch=4)

        # Grille et axes 3D
        self.grid = gl.GLGridItem()
        self.grid.setSize(20, 20, 1)
        self.grid.setSpacing(2, 2, 1)
        self.view.addItem(self.grid)

        self.axes = gl.GLAxisItem()
        self.axes.setSize(10, 10, 6)
        self.view.addItem(self.axes)

        # Surface 3D
        self.surface = gl.GLSurfacePlotItem(
            shader="shaded",
            computeNormals=True,
            smooth=True,
        )
        self.view.addItem(self.surface)

        # Labels texte dans l'espace 3D
        self._x_label_text = x_label
        self._y_label_text = y_label
        self._z_label_text = z_label
        self._init_axis_labels()

        # --- Panneau latéral pour la Colorbar (non interactive) ---
        self.cbar_widget = pg.GraphicsLayoutWidget()
        self.cbar_widget.setFixedWidth(105)
        content_layout.addWidget(self.cbar_widget, stretch=0)

        self.colorbar = pg.ColorBarItem(
            values=(0.0, 1.0),
            colorMap=self._colormap,
            label=cbar_title,
            interactive=False,  # Désactive la modification manuelle à la souris
        )
        self.cbar_widget.addItem(self.colorbar)

        # Applique la couleur de fond uniforme sur toute la figure
        self.set_background(background)

    def _init_axis_labels(self):
        """Crée les labels texte 3D au bout des axes."""
        for item in self._axis_labels:
            self.view.removeItem(item)
        self._axis_labels.clear()

        lbl_x = gl.GLTextItem(pos=(11.0, 0.0, 0.0), text=self._x_label_text, color=(255, 100, 100, 255))
        lbl_y = gl.GLTextItem(pos=(0.0, 11.0, 0.0), text=self._y_label_text, color=(100, 255, 100, 255))
        lbl_z = gl.GLTextItem(pos=(0.0, 0.0, 6.5), text=self._z_label_text, color=(120, 180, 255, 255))

        for lbl in (lbl_x, lbl_y, lbl_z):
            self.view.addItem(lbl)
            self._axis_labels.append(lbl)

    # =========================================================
    # Méthodes publiques de configuration et mise à jour
    # =========================================================

    def set_background(self, color):
        """
        Modifie la couleur de fond de toute la figure (fond global, vue 3D et colorbar).
        `color` peut être un nom ('white', 'black'), un code hex ('#1e1e1e'), ou un tuple RGB.
        """
        qcolor = pg.mkColor(color)
        hex_color = qcolor.name()

        # Détection automatique de la luminosité pour ajuster la couleur du texte
        luminance = 0.299 * qcolor.red() + 0.587 * qcolor.green() + 0.114 * qcolor.blue()
        fg_color = "#111111" if luminance > 128 else "#f0f0f0"

        # 1. Fond du widget principal et du titre
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QtGui.QPalette.ColorRole.Window, qcolor)
        self.setPalette(palette)
        self.title_label.setStyleSheet(f"color: {fg_color}; background-color: {hex_color};")

        # 2. Fond de la vue 3D OpenGL
        self.view.setBackgroundColor(qcolor)

        # 3. Fond et texte de la Colorbar
        self.cbar_widget.setBackground(qcolor)
        axis = self.colorbar.getAxis("right")
        axis.setPen(fg_color)
        axis.setTextPen(fg_color)
        axis.label.setDefaultTextColor(pg.mkColor(fg_color))

    def set_data(self, Z, auto_range=True, x_axis=None, y_axis=None):
        """Met à jour la surface 3D et recalcule les courbes de niveau."""
        N_size_y, N_size_x = Z.shape
        if x_axis is None:
            self._x = np.linspace(-0.5, 0.5, N_size_x)
        else:
            self._x = np.asarray(x_axis, dtype=np.float32)
        if y_axis is None:
            self._y = np.linspace(-0.5, 0.5, N_size_y)
        else:
            self._y = np.asarray(y_axis, dtype=np.float32)
        self._Z = np.asarray(Z, dtype=np.float32)

        if auto_range:
            self._z_min = float(np.nanmin(self._Z))
            self._z_max = float(np.nanmax(self._Z))
            self.colorbar.setLevels((self._z_min, self._z_max))

        self._update_surface_colors()
        self._update_contours()

    def set_title(self, title: str):
        """Modifie le titre principal du graphique."""
        self.title_label.setText(title)

    def set_colorbar_title(self, title: str):
        """Modifie le titre unique de la barre de couleurs."""
        self.colorbar.setLabel("right", text=title)

    def set_color_range(self, vmin: float, vmax: float):
        """Modifie l'intervalle (range) de la colorbar et recolorise la surface."""
        self._z_min = float(vmin)
        self._z_max = float(vmax)
        self.colorbar.setLevels((self._z_min, self._z_max))
        self._update_surface_colors()

    def set_axis_labels(self, x_label=None, y_label=None, z_label=None):
        """Modifie les labels des axes X, Y et Z."""
        if x_label is not None:
            self._x_label_text = x_label
        if y_label is not None:
            self._y_label_text = y_label
        if z_label is not None:
            self._z_label_text = z_label
        self._init_axis_labels()

    def set_n_contours(self, n_contours: int):
        """Modifie le nombre de courbes de niveau et les redessine."""
        self._n_contours = max(0, int(n_contours))
        self._update_contours()

    # =========================================================
    # Méthodes internes de rendu
    # =========================================================

    def _update_surface_colors(self):
        if self._Z is None:
            return
        span = (self._z_max - self._z_min) if (self._z_max != self._z_min) else 1e-9
        z_norm = np.clip((self._Z - self._z_min) / span, 0.0, 1.0)
        colors = self._colormap.map(z_norm, mode="float")
        self.surface.setData(x=self._x, y=self._y, z=self._Z, colors=colors)

    def _update_contours(self):
        """Calcule les isolignes via pg.isocurve et les trace en 3D sur la surface."""
        for item in self._contour_items:
            self.view.removeItem(item)
        self._contour_items.clear()

        if self._Z is None or self._n_contours <= 0:
            return

        z_min, z_max = float(np.nanmin(self._Z)), float(np.nanmax(self._Z))
        if np.isclose(z_min, z_max):
            return

        levels = np.linspace(z_min, z_max, self._n_contours + 2)[1:-1]
        nx, ny = self._Z.shape
        x_min, x_max = float(self._x[0]), float(self._x[-1])
        y_min, y_max = float(self._y[0]), float(self._y[-1])

        z_offset = 0.015 * (z_max - z_min)

        for level in levels:
            curves = pg.isocurve(self._Z, level=level, connected=True)
            for curve in curves:
                pts = np.asarray(curve, dtype=np.float32)
                if len(pts) < 2:
                    continue
                xs = x_min + (pts[:, 0] / (nx - 1)) * (x_max - x_min)
                ys = y_min + (pts[:, 1] / (ny - 1)) * (y_max - y_min)
                zs = np.full_like(xs, level + z_offset)

                line_pts = np.column_stack([xs, ys, zs])
                line = gl.GLLinePlotItem(
                    pos=line_pts,
                    color=(1.0, 1.0, 1.0, 0.75),
                    width=1.4,
                    antialias=True,
                )
                self.view.addItem(line)
                self._contour_items.append(line)


# =========================================================
# Exemple d'utilisation
# =========================================================
if __name__ == "__main__":
    app = pg.mkQApp("Test Wavefront3D")

    n = 80
    x = np.linspace(-8, 8, n)
    y = np.linspace(-8, 8, n)
    X, Y = np.meshgrid(x, y, indexing="ij")
    R = np.hypot(X, Y) + 1e-6
    Z = 3.5 * np.sin(R) / R + 0.04 * (X**2 - Y**2)

    widget = Surface3D(
        title="Analyse de surface optique",
        x_label="X (mm)",
        y_label="Y (mm)",
        z_label="WFE (µm)",
        cbar_title="Défaut (µm)",
        colormap="viridis",
        n_contours=12,
        background="#181c24",
    )
    widget.resize(1000, 720)
    widget.set_data(Z, x_axis=x, y_axis=y)

    # Modifications dynamiques :
    widget.set_title("Front d'onde mesuré - Pupille 16 mm")
    widget.set_colorbar_title("OPD (waves)")
    widget.set_color_range(-1.5, 3.0)
    widget.set_n_contours(6)
    widget.set_background("#20242c")  # Ex. : fonctionne aussi avec "white" ou "#ffffff"

    widget.show()
    app.exec()
