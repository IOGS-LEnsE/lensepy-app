
import sys
from pathlib import Path

import numpy as np
import pyqtgraph as pg
import pyqtgraph.opengl as gl

from skimage.measure import find_contours

from PyQt6.QtCore import Qt
from PyQt6.QtGui import (
    QColor,
    QPainter,
    QLinearGradient,
    QImage,
)
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QSizePolicy,
)

try:
    import cv2
except ImportError:
    cv2 = None


# ============================================================
# Color legend
# ============================================================

class ColorLegend(QWidget):
    """Colorbar verticale avec nom de la grandeur et valeurs Z."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.cmap = pg.colormap.get("viridis")
        self.zmin = 0.0
        self.zmax = 1.0
        self.title = "Z"

        self.setMinimumWidth(85)
        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Expanding
        )

    def set_colormap(self, cmap):
        self.cmap = pg.colormap.get(cmap)
        self.update()

    def set_range(self, zmin, zmax):
        self.zmin = float(zmin)
        self.zmax = float(zmax)
        self.update()

    def set_label(self, title):
        self.title = str(title)
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        w = self.width()
        h = self.height()

        # Titre
        painter.drawText(
            0, 15, w, 20,
            Qt.AlignmentFlag.AlignCenter,
            self.title
        )

        # Barre de couleur
        x = 10
        y = 40
        bar_width = 22
        bar_height = max(20, h - 85)

        gradient = QLinearGradient(
            x, y + bar_height,
            x, y
        )

        for t in np.linspace(0, 1, 100):
            color = self.cmap.map(
                float(t),
                mode="qcolor"
            )
            gradient.setColorAt(float(t), color)

        painter.fillRect(
            x, y, bar_width, bar_height,
            gradient
        )

        painter.setPen(Qt.GlobalColor.black)

        # Valeurs min / max
        painter.drawText(
            x + 28, y + 8, 48, 20,
            f"{self.zmax:.3g}"
        )

        painter.drawText(
            x + 28, y + bar_height,
            48, 20,
            f"{self.zmin:.3g}"
        )

        painter.end()


# ============================================================
# Base class
# ============================================================

class WaveFrontBase(QWidget):
    """Classe de base commune aux visualisations WaveFront."""

    def __init__(self, parent=None):

        super().__init__(parent)

        self.title = "WaveFront"
        self.x_label = "X"
        self.y_label = "Y"
        self.z_label = "Z"

        self.x = None
        self.y = None
        self.z = None

        self.levels = 15
        self.cmap_name = "viridis"

        self.cmap = pg.colormap.get(self.cmap_name)

        self.title_label = QLabel(self.title)
        self.title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.legend = ColorLegend()
        self.legend.set_colormap(self.cmap_name)
        self.legend.set_label(self.z_label)

        self.legend_widget = QWidget()
        self.legend_layout = QVBoxLayout(
            self.legend_widget
        )
        self.legend_layout.setContentsMargins(0, 0, 0, 0)
        self.legend_layout.addWidget(self.legend)

    # --------------------------------------------------------
    # Public API
    # --------------------------------------------------------

    def set_title(self, title):
        self.title = str(title)
        self.title_label.setText(self.title)

    def set_axes(self, x="X", y="Y", z="Z"):

        self.x_label = str(x)
        self.y_label = str(y)
        self.z_label = str(z)

        self.legend.set_label(self.z_label)

        self._update_axes()

    def set_colormap(self, name):

        self.cmap_name = str(name)
        self.cmap = pg.colormap.get(name)

        self.legend.set_colormap(name)

        if self.z is not None:
            self._update_plot()

    def get_colormaps(self):
        return pg.colormap.listMaps()

    def set_levels(self, levels):

        if isinstance(levels, int):
            if levels < 1:
                raise ValueError(
                    "Le nombre de niveaux doit être >= 1"
                )
        else:
            levels = np.asarray(levels, dtype=float)

            if levels.ndim != 1 or len(levels) == 0:
                raise ValueError(
                    "Les niveaux doivent être un tableau 1D non vide"
                )

            if not np.all(np.isfinite(levels)):
                raise ValueError(
                    "Les niveaux doivent être finis"
                )

            levels = np.sort(levels)

        self.levels = levels

        if self.z is not None:
            self._update_plot()

    def set_data(self, z, x=None, y=None):

        z = np.asarray(z, dtype=float)

        if z.ndim != 2:
            raise ValueError(
                "Z doit être une matrice 2D"
            )

        if min(z.shape) < 2:
            raise ValueError(
                "La matrice doit avoir au moins 2 lignes et 2 colonnes"
            )

        if not np.all(np.isfinite(z)):
            raise ValueError(
                "Les données Z doivent être finies"
            )

        ny, nx = z.shape

        if x is None:
            x = np.arange(nx, dtype=float)

        if y is None:
            y = np.arange(ny, dtype=float)

        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)

        if x.ndim != 1 or len(x) != nx:
            raise ValueError(
                "X doit être un vecteur de longueur Z.shape[1]"
            )

        if y.ndim != 1 or len(y) != ny:
            raise ValueError(
                "Y doit être un vecteur de longueur Z.shape[0]"
            )

        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
            raise ValueError("X et Y doivent être finis")

        if not (np.all(np.diff(x) > 0) or
                np.all(np.diff(x) < 0)):
            raise ValueError("X doit être monotone")

        if not (np.all(np.diff(y) > 0) or
                np.all(np.diff(y) < 0)):
            raise ValueError("Y doit être monotone")

        self.x = x
        self.y = y
        self.z = z

        self.legend.set_range(
            np.min(z),
            np.max(z)
        )

        self._update_plot()

    def set_levels_from_data(self, number=15):

        self.set_levels(number)

    # --------------------------------------------------------
    # Internal methods
    # --------------------------------------------------------

    def _get_levels(self):

        zmin = np.min(self.z)
        zmax = np.max(self.z)

        if isinstance(self.levels, int):

            return np.linspace(
                zmin, zmax, self.levels + 2
            )[1:-1]

        return self.levels[
            (self.levels > zmin) &
            (self.levels < zmax)
        ]

    def _get_color(self, level):

        zmin = np.min(self.z)
        zmax = np.max(self.z)

        if zmax == zmin:
            t = 0.5
        else:
            t = (level - zmin) / (zmax - zmin)

        return self.cmap.map(
            float(t),
            mode="qcolor"
        )

    def _get_contours(self):

        contours = []

        for level in self._get_levels():

            paths = find_contours(
                self.z,
                level=level
            )

            for path in paths:

                if len(path) < 2:
                    continue

                rows = path[:, 0]
                cols = path[:, 1]

                # Conversion coordonnées matrice -> coordonnées réelles
                xx = np.interp(
                    cols,
                    np.arange(len(self.x)),
                    self.x
                )

                yy = np.interp(
                    rows,
                    np.arange(len(self.y)),
                    self.y
                )

                contours.append(
                    (level, xx, yy)
                )

        return contours

    def _update_axes(self):
        pass

    def _update_plot(self):
        pass

    # --------------------------------------------------------
    # PNG export
    # --------------------------------------------------------

    def save_png(self, filename, scale=1):

        filename = str(filename)

        if scale < 1:
            raise ValueError("scale doit être >= 1")

        pixmap = self.grab()

        if scale != 1:
            pixmap = pixmap.scaled(
                int(pixmap.width() * scale),
                int(pixmap.height() * scale),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

        image = pixmap.toImage().convertToFormat(
            QImage.Format.Format_RGBA8888
        )

        if cv2 is not None:

            ptr = image.bits()

            array = np.frombuffer(
                ptr,
                dtype=np.uint8,
                count=image.sizeInBytes()
            )

            array = array.reshape(
                image.height(),
                image.width(),
                4
            )

            # RGBA -> BGRA
            array = cv2.cvtColor(
                array,
                cv2.COLOR_RGBA2BGRA
            )

            if not cv2.imwrite(filename, array):
                raise IOError(
                    f"Impossible d'écrire {filename}"
                )

        else:

            if not image.save(filename, "PNG"):
                raise IOError(
                    f"Impossible d'écrire {filename}"
                )

    def save(self, filename, scale=1):
        """Alias de save_png."""
        self.save_png(filename, scale)


# ============================================================
# WaveFront 2D
# ============================================================

class WaveFront2D(WaveFrontBase):
    """
    Visualisation 2D des lignes de niveaux.

    Z est une matrice (ny, nx).
    X et Y sont des vecteurs de coordonnées.
    """

    def __init__(self, parent=None):

        super().__init__(parent)

        self.plot = pg.PlotWidget()

        self.plot.setBackground("w")
        self.plot.showGrid(
            x=True,
            y=True,
            alpha=0.25
        )

        self.plot.getPlotItem().getAxis(
            "bottom"
        ).setPen("k")

        self.plot.getPlotItem().getAxis(
            "left"
        ).setPen("k")

        self.plot.getPlotItem().getAxis(
            "bottom"
        ).setTextPen("k")

        self.plot.getPlotItem().getAxis(
            "left"
        ).setTextPen("k")

        self.plot.getPlotItem().setLabel(
            "bottom", self.x_label
        )

        self.plot.getPlotItem().setLabel(
            "left", self.y_label
        )

        layout = QVBoxLayout(self)

        layout.addWidget(self.title_label)

        content = QHBoxLayout()

        content.addWidget(self.plot, stretch=1)
        content.addWidget(self.legend_widget)

        layout.addLayout(content)

    def _update_axes(self):

        self.plot.setLabel(
            "bottom", self.x_label
        )

        self.plot.setLabel(
            "left", self.y_label
        )

    def _update_plot(self):

        if self.z is None:
            return

        self.plot.clear()

        contours = self._get_contours()

        for level, xx, yy in contours:

            color = self._get_color(level)

            self.plot.plot(
                xx,
                yy,
                pen=pg.mkPen(
                    color=color,
                    width=1.8
                )
            )


# ============================================================
# WaveFront 3D
# ============================================================

class WaveFront3D(WaveFrontBase):
    """
    Visualisation 3D des lignes de niveaux.

    Chaque ligne est une intersection de la surface Z(X,Y)
    avec un plan horizontal Z = constante.

    Aucune surface pleine n'est générée.
    """

    def __init__(self, parent=None):

        super().__init__(parent)

        self.view = gl.GLViewWidget()

        self.view.setBackgroundColor("w")

        self.view.opts["distance"] = 40

        self.grid = None
        self.axis = None

        layout = QVBoxLayout(self)

        layout.addWidget(self.title_label)

        content = QHBoxLayout()

        content.addWidget(self.view, stretch=1)
        content.addWidget(self.legend_widget)

        layout.addLayout(content)

    def _update_axes(self):

        self._update_plot()

    def _update_plot(self):

        if self.z is None:
            return

        self.view.clear()

        xmin = np.min(self.x)
        xmax = np.max(self.x)

        ymin = np.min(self.y)
        ymax = np.max(self.y)

        zmin = np.min(self.z)
        zmax = np.max(self.z)

        xsize = xmax - xmin
        ysize = ymax - ymin

        zsize = zmax - zmin

        # Évite les dimensions nulles
        if xsize == 0:
            xsize = 1

        if ysize == 0:
            ysize = 1

        if zsize == 0:
            zsize = 1

        center_x = (xmin + xmax) / 2
        center_y = (ymin + ymax) / 2

        # Grille de référence
        grid = gl.GLGridItem()

        grid.setSize(
            x=xsize,
            y=ysize
        )

        grid.setSpacing(
            x=xsize / 10,
            y=ysize / 10
        )

        grid.translate(
            center_x,
            center_y,
            zmin
        )

        self.view.addItem(grid)

        # Axes 3D
        axis = gl.GLAxisItem()

        axis.setSize(
            x=xsize,
            y=ysize,
            z=zsize
        )

        axis.translate(
            xmin,
            ymin,
            zmin
        )

        self.view.addItem(axis)

        # Lignes de niveaux
        contours = self._get_contours()

        for level, xx, yy in contours:

            zz = np.full(
                len(xx),
                level,
                dtype=np.float32
            )

            points = np.column_stack(
                (xx, yy, zz)
            ).astype(np.float32)

            color = self._get_color(level)

            rgba = color.getRgbF()

            line = gl.GLLinePlotItem(
                pos=points,
                color=rgba,
                width=2,
                antialias=True,
                mode="line_strip"
            )

            self.view.addItem(line)

        # Positionnement de la caméra
        self.view.opts["center"] = pg.Vector(
            center_x,
            center_y,
            (zmin + zmax) / 2
        )

        self.view.opts["distance"] = max(
            xsize, ysize, zsize
        ) * 2.5


# ============================================================
# Example
# ============================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    # Données de test
    x = np.linspace(-5, 5, 150)
    y = np.linspace(-5, 5, 150)

    X, Y = np.meshgrid(x, y)

    Z = (
        np.sin(np.sqrt(X**2 + Y**2))
        * np.exp(-0.08 * (X**2 + Y**2))
    )

    # --------------------------------------------------------
    # 2D
    # --------------------------------------------------------

    w2d = WaveFront2D()

    w2d.set_title("WaveFront 2D")
    w2d.set_axes("Distance X", "Distance Y", "Amplitude")
    w2d.set_colormap("plasma")
    w2d.set_levels(20)
    w2d.set_data(Z, x, y)

    w2d.resize(900, 600)
    w2d.show()

    # --------------------------------------------------------
    # 3D
    # --------------------------------------------------------

    w3d = WaveFront3D()

    w3d.set_title("WaveFront 3D")
    w3d.set_axes("X", "Y", "Amplitude")
    w3d.set_colormap("viridis")
    w3d.set_levels(20)
    w3d.set_data(Z, x, y)

    w3d.resize(900, 600)
    w3d.show()

    sys.exit(app.exec())
