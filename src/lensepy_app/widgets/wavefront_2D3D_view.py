"""
Front d'onde d'un système optique (phase-shifting à 4 pas) :
affichage 3D (OpenGL) et 2D (image) sous forme de QWidget, pyqtgraph.

Classes : Wavefront3D, Wavefront2D (même API), ViewLink (zoom synchronisé).

Dépendances : pip install numpy pyqtgraph PyQt5 PyOpenGL
Optionnel   : pip install scikit-image   (meilleur déroulement de phase)
              pip install matplotlib     (colormaps matplotlib)
"""
import sys
import numpy as np
from matplotlib import pyplot as plt
from PyQt6.QtGui import QPixmap, QColor, QPainter

from lensepy_app import *
from lensepy_app.appli import *
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from pyqtgraph.Qt import QtWidgets, QtCore
from pyqtgraph.Qt.QtWidgets import QApplication, QWidget, QLabel

from pyqtgraph.Qt.QtCore import pyqtSignal, Qt, QObject


# ======================================================================
# Classe de base : données, stats, colormap, sous-échantillonnage
# ======================================================================
class _WavefrontBase(ModuleWidget):
    """
    Common class :
        set_data(W, masque=None, X=None, Y=None)
        set_colormap(name)
        set_subsample(k, methode=None)     # "moyenne" ou "decimation"
        pv, rms                            # propriétés (pleine résolution)
    Signal : stats_changed(pv, rms)
    """
    stats_changed = pyqtSignal(float, float)

    def __init__(self, title='', parent=None, colormap="viridis", subsample=1,
                 subsample_method="moyenne", disp_cmap=True,
                 disp_pvrms=False, label_z=''):
        super().__init__(parent=parent)
        self._cmap_name = colormap
        self._k = max(1, int(subsample))
        self._methode = subsample_method
        self._disp_cmap = disp_cmap
        self.disp_pvrms = disp_pvrms
        self.label_z = label_z
        # Title
        self.title = title
        if title != '':
            self._title_label = QtWidgets.QLabel(self.title)
            self._title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._title_label.setStyleSheet(STYLE_H1[self.global_theme][self.global_mode])
        else:
            self._title_label = None

        # Données en pleine résolution
        self._W = self._mask = self._X = self._Y = None
        self._pv = self._rms = np.nan

        self.label_PV_RMS = QLabel("PV = –   RMS = –")
        self.label_PV_RMS.setStyleSheet(STYLE_H2[self.global_theme][self.global_mode])
        self.label_PV_RMS.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._build_ui()

    # --- à implémenter dans les sous-classes -------------------------
    def _build_ui(self):
        raise NotImplementedError

    def _refresh(self):
        raise NotImplementedError

    def set_title(self, value):
        if self._title_label is not None:
            self.title = value
            self._title_label.setText(value)

    # --- public API -------------------------------------------------
    def set_data(self, W, mask=None, x_axis=None, y_axis=None):
        """
        :param W: wavefront 2D (λ)
        :param masque : booléen (pupille).
        :param X:   grilles 2D
        :param Y:   grilles 2D.
        """
        W = np.asarray(W, dtype=float)
        if mask is None:
            mask = np.isfinite(W)
        if x_axis is None or y_axis is None:
            x = np.linspace(-1, 1, W.shape[1])
            y = np.linspace(-1, 1, W.shape[0])
        else:
            x = x_axis
            y = y_axis
        X, Y = np.meshgrid(x, y)

        self._W, self._mask, self._X, self._Y = W, np.asarray(mask, bool), X, Y

        vals = W[self._mask]
        self._pv = float(vals.max() - vals.min())
        self._rms = float(vals.std())
        self.label_PV_RMS.setText("PV = %.3f λ     RMS = %.3f λ" % (self._pv, self._rms))
        self.stats_changed.emit(self._pv, self._rms)
        self._refresh()

    def set_colormap(self, name):
        self._cmap_name = name
        if self._W is not None:
            self._refresh()

    def set_subsample(self, k, methode=None):
        self._k = max(1, int(k))
        if methode is not None:
            self._methode = methode
        if self._W is not None:
            self._refresh()

    @property
    def pv(self):
        return self._pv

    @property
    def rms(self):
        return self._rms

    def save_image(self, path, background='white'):
        '''
        path = str(path)
        pixmap = self.grab()
        return pixmap.save(path, "PNG")
        '''
        """Sauvegarde le widget en PNG avec un fond temporaire."""
        self._set_export_background(background)

        try:
            QtWidgets.QApplication.processEvents()
            pixmap = self.grab()
            return pixmap.save(str(path), "PNG")
        finally:
            self._restore_export_background()

    def _set_export_background(self, background):
        """À implémenter dans les sous-classes."""
        pass

    def _restore_export_background(self):
        """À implémenter dans les sous-classes."""
        pass

    # --- utilitaires internes ----------------------------------------
    def _get_cmap(self):
        try:
            return pg.colormap.get(self._cmap_name)
        except Exception:
            return pg.colormap.get(self._cmap_name, source="matplotlib")

    @staticmethod
    def _sub_sampling(W, masque, X, Y, k, methode):
        if k <= 1:
            return W, masque, X, Y
        if methode == "decimation":
            s = np.s_[::k, ::k]
            return W[s], masque[s], X[s], Y[s]

        # Moyenne par blocs k x k sur les pixels valides de la pupille
        n = (W.shape[0] // k) * k
        m = (W.shape[1] // k) * k
        blocs = lambda A: A[:n, :m].reshape(n // k, k, m // k, k)

        cnt = blocs(masque.astype(float)).sum(axis=(1, 3))
        Wb = blocs(np.where(masque, W, 0.0)).sum(axis=(1, 3)) / np.maximum(cnt, 1)
        Xb = blocs(X).mean(axis=(1, 3))
        Yb = blocs(Y).mean(axis=(1, 3))
        mb = cnt >= 0.5 * k * k
        return np.where(mb, Wb, 0.0), mb, Xb, Yb

    def _donnees_affichage(self):
        """Renvoie W, masque, X, Y sous-échantillonnés + cmap, vmin, vmax (pleine résolution)."""
        W, masque, X, Y = self._sub_sampling(
            self._W, self._mask, self._X, self._Y, self._k, self._methode)
        vals = self._W[self._mask]
        return W, masque, X, Y, self._get_cmap(), vals.min(), vals.max()


# ======================================================================
# Affichage 3D (OpenGL)
# ======================================================================
class _GLView(gl.GLViewWidget):
    """GLViewWidget qui émet cameraChanged quand le zoom ou le centre change."""
    cameraChanged = QtCore.Signal()

    def _etat(self):
        c = self.opts["center"]
        return (self.opts["distance"], c.x(), c.y(), c.z())

    def _puis_signaler(self, handler, ev):
        avant = self._etat()
        handler(ev)
        if self._etat() != avant:
            self.cameraChanged.emit()

    def wheelEvent(self, ev):
        self._puis_signaler(super().wheelEvent, ev)

    def mouseMoveEvent(self, ev):
        self._puis_signaler(super().mouseMoveEvent, ev)


class Wavefront3D(_WavefrontBase):
    """Surface 3D OpenGL + barre de couleur + stats. set_z_scale() en plus."""
    view_changed = pyqtSignal()

    def __init__(self, title='', parent=None, colormap="viridis", subsample=1,
                 subsample_method="moyenne", z_scale=1.0, disp_cmap=True,
                 y_axis_inverted=False, initial_distance=10):
        self._z_scale = z_scale
        self._y_inverted = y_axis_inverted
        self.init_dist = initial_distance
        super().__init__(title, parent, colormap, subsample, subsample_method,
                         disp_cmap=disp_cmap)

    def _build_ui(self):
        self._surf = None

        self.view = _GLView()
        self.view.cameraChanged.connect(self.view_changed)
        self.view.setBackgroundColor("k")
        self.view.setCameraPosition(distance=self.init_dist, elevation=60, azimuth=-90)

        grille = gl.GLGridItem()
        grille.setSize(2, 2)
        grille.setSpacing(0.25, 0.25)
        grille.translate(0, 0, -1.2)
        self.view.addItem(grille)

        axes = gl.GLAxisItem()
        axes.setSize(1.2, 1.2, 1.2)
        self.view.addItem(axes)

        # Colorbar
        self._cb_widget = pg.GraphicsLayoutWidget()
        self._cb_widget.setFixedWidth(100)
        self._cb_plot = self._cb_widget.addPlot()
        self._cb_plot.setMenuEnabled(False)  # No sub menu / options on graph
        self._cb_img = pg.ImageItem()
        self._cb_plot.addItem(self._cb_img)
        self._cb_plot.hideAxis("bottom")
        self._cb_plot.hideAxis("left")
        self._cb_plot.showAxis("right")
        self._cb_plot.getAxis("right").setLabel("Front d'onde (λ)")
        self._cb_plot.setMouseEnabled(False, False)
        self._cb_plot.setMenuEnabled(False)

        haut = QtWidgets.QHBoxLayout()
        haut.addWidget(self.view, stretch=1)
        haut.addWidget(self._cb_widget)
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        if self._title_label is not None:
            lay.addWidget(self._title_label)
        lay.addLayout(haut, stretch=1)
        if self.disp_pvrms:
            lay.addWidget(self.label_PV_RMS)

        self._cb_widget.setVisible(self._disp_cmap)

    # --- état de la vue (pour la synchronisation avec la vue 2D) -----
    def view_state(self):
        """(cx, cy, largeur) : largeur = étendue en x visible au point visé."""
        o = self.view.opts
        c = o["center"]
        largeur = 2 * o["distance"] * np.tan(np.radians(o["fov"]) / 2)
        cy = -c.y() if self._y_inverted else c.y()
        return c.x(), cy, largeur

    def set_view_state(self, largeur=None, cx=None, cy=None):
        o = self.view.opts
        c = o["center"]

        # Modifier la distance uniquement si le zoom est synchronisé
        if largeur is not None:
            o["distance"] = largeur / (
                    2 * np.tan(np.radians(o["fov"]) / 2)
            )

        if cy is not None and self._y_inverted:
            cy = -cy

        o["center"] = pg.Vector(
            c.x() if cx is None else cx,
            c.y() if cy is None else cy,
            c.z()
        )

        self.view.update()

    def set_z_scale(self, z_scale):
        self._z_scale = z_scale
        if self._W is not None:
            self._refresh()

    def set_colorbar_visible(self, visible):
        """Affiche ou masque la barre de couleur à droite de la vue 3D."""
        self._disp_cmap = bool(visible)
        self._cb_widget.setVisible(self._disp_cmap)

    def _refresh(self):
        W, masque, X, Y, cmap, vmin, vmax = self._donnees_affichage()
        etendue = max(vmax - vmin, 1e-12)

        norm = np.clip((W - vmin) / etendue, 0, 1)
        colors = cmap.map(
            norm.ravel(), mode="float"
        ).reshape(*W.shape, 4)

        colors[~masque, 3] = 0.0

        z = np.where(
            masque,
            W,
            self._W[self._mask].mean()
        )

        z = z * self._z_scale / max(
            abs(vmin), abs(vmax), 1e-12
        )

        if self._surf is not None:
            self.view.removeItem(self._surf)

        self._surf = gl.GLSurfacePlotItem(
            x=X[0, :],
            y=Y[:, 0],
            z=z.T,
            colors=colors.transpose(1, 0, 2),
            shader=None,
            smooth=True,
            computeNormals=False
        )

        self._surf.setGLOptions("translucent")
        self.view.addItem(self._surf)

        # Colorbar
        self._cb_img.setImage(
            np.linspace(0, 1, 256)[:, None],
            levels=(0, 1)
        )
        self._cb_img.setColorMap(cmap)

        self._cb_img.setRect(
            QtCore.QRectF(0, vmin, 1, etendue)
        )

        self._cb_plot.setXRange(0, 1, padding=0)
        self._cb_plot.setYRange(vmin, vmax, padding=0)

    def _refresh2(self):
        W, masque, X, Y, cmap, vmin, vmax = self._donnees_affichage()
        etendue = max(vmax - vmin, 1e-12)

        X3D = X[0, :]
        Y3D = -Y[:, 0] if self._y_inverted else Y[:, 0]

        norm = np.clip((W - vmin) / etendue, 0, 1)
        colors = cmap.map(norm.ravel(), mode="float").reshape(*W.shape, 4)
        colors[~masque, 3] = 0.0              # hors pupille : transparent

        z = np.where(masque, W, self._W[self._mask].mean())
        z = z * self._z_scale / max(abs(vmin), abs(vmax), 1e-12)

        if self._surf is not None:
            self.view.removeItem(self._surf)
        self._surf = gl.GLSurfacePlotItem(
            x=X3D, y=Y3D,
            z=np.flipud(z).T,
            colors=np.flipud(colors).transpose(1, 0, 2),
            shader=None, smooth=True, computeNormals=False)
        self._surf.setGLOptions("translucent")
        self.view.addItem(self._surf)
        # Barre de couleur (1 colonne x 256 lignes, croissante vers le haut)
        self._cb_img.setImage(np.linspace(0, 1, 256)[None, :], levels=(0, 1))
        self._cb_img.setColorMap(cmap)
        self._cb_img.setRect(QtCore.QRectF(0, vmin, 1, etendue))
        self._cb_plot.setXRange(0, 1, padding=0)
        self._cb_plot.setYRange(vmin, vmax, padding=0)

    def _set_export_background(self, background):
        self._old_export_background = self.view.opts["bgcolor"]
        self.view.setBackgroundColor(background)
        self.view.repaint()

    def _restore_export_background(self):
        self.view.setBackgroundColor(self._old_export_background)

# ======================================================================
# Affichage 2D (image)
# ======================================================================
class Wavefront2D(_WavefrontBase):
    """Carte 2D du front d'onde (ImageItem) + ColorBarItem + stats."""
    view_changed = QtCore.Signal()

    def _build_ui(self):
        self.glw = pg.GraphicsLayoutWidget()
        self.plot = self.glw.addPlot()
        self.plot.setMenuEnabled(False)  # No sub menu / options on graph
        self.plot.setAspectLocked(True)
        self.plot.setLabel("bottom", "x (pupille normalisée)")
        self.plot.setLabel("left", "y (pupille normalisée)")
        self.plot.getViewBox().sigRangeChanged.connect(
            lambda *args: self.view_changed.emit())

        self.img = pg.ImageItem()             # tableau indexé [x, y] (col-major)
        self.plot.addItem(self.img)

        self.cbar = pg.ColorBarItem(values=(0, 1), interactive=False,
                                    label=self.label_z)
        self.cbar.setImageItem(self.img, insert_in=self.plot)

        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        if self._title_label is not None:
            lay.addWidget(self._title_label)
        lay.addWidget(self.glw, stretch=1)
        if self.disp_pvrms:
            lay.addWidget(self.label_PV_RMS)

    def set_x_label(self, label):
        self.plot.setLabel("bottom", label)

    def set_y_label(self, label):
        self.plot.setLabel("left", label)

    def set_scale(self, label, range=(0, 1)):
        self.cbar = pg.ColorBarItem(values=range, interactive=False,
                                    label=label)

    # --- état de la vue (pour la synchronisation avec la vue 3D) -----
    def view_state(self):
        """(cx, cy, largeur) : centre et étendue en x de la zone visible."""
        r = self.plot.getViewBox().viewRect()
        return r.center().x(), r.center().y(), r.width()

    def set_view_state(self, largeur=None, cx=None, cy=None):
        vb = self.plot.getViewBox()
        r = vb.viewRect()

        if r.width() <= 0:
            return

        # Si largeur=None, conserver le zoom 2D actuel
        largeur_dst = r.width() if largeur is None else largeur

        cx = r.center().x() if cx is None else cx
        cy = r.center().y() if cy is None else cy

        h = r.height() * largeur_dst / r.width()

        vb.setRange(
            xRange=(
                cx - largeur_dst / 2,
                cx + largeur_dst / 2
            ),
            yRange=(cy - h / 2, cy + h / 2),
            padding=0
        )

    def _refresh_lines(self):
        W, masque, X, Y, cmap, vmin, vmax = self._donnees_affichage()

        # --- Affichage de l'image ---
        img = np.where(masque, W, np.nan)
        self.img.setImage(img, autoLevels=False)
        self.cbar.setColorMap(cmap)
        self.cbar.setLevels((vmin, vmax))

        # --- Ajout des courbes de niveau ---
        # Nettoyer les anciennes courbes
        for item in self.plot.items:
            if isinstance(item, pg.PlotCurveItem) and not isinstance(item, pg.ColorBarItem):
                self.plot.removeItem(item)

        levels = np.linspace(vmin, vmax, 6)
        cs = plt.contour(X, Y, W, levels=levels)

        # COMPATIBILITÉ MATPLOTLIB 3.8+
        # On itère directement sur l'objet cs ou sur cs.collections selon la version
        collections = getattr(cs, 'collections', [cs])

        for collection in collections:
            for path in collection.get_paths():
                v = path.vertices
                curve = pg.PlotCurveItem(v[:, 0], v[:, 1], pen=pg.mkPen('w', width=0.8))
                self.plot.addItem(curve)

        # Position/échelle de l'image
        nx, ny = W.shape[1], W.shape[0]
        dx = (X.max() - X.min()) / max(nx - 1, 1)
        dy = (Y.max() - Y.min()) / max(ny - 1, 1)
        self.img.setRect(QtCore.QRectF(X.min() - dx / 2, Y.min() - dy / 2, dx * nx, dy * ny))
        self.plot.autoRange()

    def _refresh(self):
        W, masque, X, Y, cmap, vmin, vmax = self._donnees_affichage()

        # Hors pupille : NaN (rendu transparent)
        img = np.where(masque, W, np.nan)
        self.img.setImage(img, autoLevels=False)    # .T : [x, y]
        self.cbar.setColorMap(cmap)
        self.cbar.setLevels((vmin, vmax))

        # Position/échelle de l'image en coordonnées de la pupille
        nx, ny = W.shape[1], W.shape[0]
        dx = (X.max() - X.min()) / max(nx - 1, 1)
        dy = (Y.max() - Y.min()) / max(ny - 1, 1)
        self.img.setRect(QtCore.QRectF(X.min() - dx / 2, Y.min() - dy / 2,
                                       dx * nx, dy * ny))
        self.plot.autoRange()

    def _set_export_background(self, background):
        self._old_export_background = self.glw.backgroundBrush()
        self.glw.setBackground(background)

    def _restore_export_background(self):
        self.glw.setBackground(self._old_export_background)


class ViewLink(QObject):
    """
    Synchronizes zoom between deux widgets Wavefront2D / Wavefront3D,
    in both direction.
    Need to be stored in a variable:
        link = ViewLink(w2d, w3d)
        link.set_enabled(False)
    """
    def __init__(
            self, a, b, pan=True, zoom=True,
            sync_initial=True, parent=None
    ):
        super().__init__(parent)

        self._a = a
        self._b = b
        self._pan = pan
        self._zoom = zoom
        self._busy = False
        self._enabled = True

        a.view_changed.connect(lambda: self._sync(a, b))
        b.view_changed.connect(lambda: self._sync(b, a))

        if sync_initial:
            self._sync(a, b)

    def set_enabled(self, on):
        self._enabled = bool(on)
        if self._enabled:
            self._sync(self._a, self._b)

    def _sync(self, src, dst):
        if self._busy or not self._enabled:
            return

        self._busy = True
        try:
            cx, cy, largeur = src.view_state()

            # Si zoom=False, largeur=None :
            # la destination conserve son propre zoom.
            largeur_dst = largeur if self._zoom else None

            if self._pan:
                dst.set_view_state(largeur_dst, cx, cy)
            elif self._zoom:
                dst.set_view_state(largeur_dst)

        finally:
            self._busy = False




# ======================================================================
# Traitement : simulation + phase-shifting
# ======================================================================
def pupille(n):
    x = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(x, x)
    R = np.hypot(X, Y)
    return X, Y, R, R <= 1.0


def front_d_onde_simule(X, Y, R):
    """Aberrations (en longueurs d'onde) : défocus, astigmatisme, coma, sphérique."""
    TH = np.arctan2(Y, X)
    return (0.30 * (2 * R**2 - 1)
            + 0.25 * R**2 * np.cos(2 * TH)
            + 0.15 * (3 * R**3 - 2 * R) * np.cos(TH)
            + 0.10 * (6 * R**4 - 6 * R**2 + 1)
            + 0.4 * X + 0.2 * Y)


def interferogrammes(W, masque, bruit=0.02):
    phi = 2 * np.pi * W
    return [np.where(masque, 0.5 + 0.4 * np.cos(phi + d) + bruit * np.random.randn(*W.shape), 0.0)
            for d in np.array([0, 0.5, 1.0, 1.5]) * np.pi]


def phase_4_pas(I1, I2, I3, I4):
    return np.arctan2(I4 - I2, I1 - I3)


def derouler(phase, masque):
    try:
        from skimage.restoration import unwrap_phase
        return np.asarray(unwrap_phase(np.ma.array(phase, mask=~masque)).filled(0))
    except ImportError:
        return np.unwrap(np.unwrap(phase, axis=0), axis=1)


def retirer_piston_tilt(W, X, Y, masque):
    A = np.column_stack([np.ones(masque.sum()), X[masque], Y[masque]])
    coef, *_ = np.linalg.lstsq(A, W[masque], rcond=None)
    return W - (coef[0] + coef[1] * X + coef[2] * Y)


# ======================================================================
# Démo : 2D et 3D côte à côte, colormap et sous-échantillonnage partagés
# ======================================================================
if __name__ == "__main__":
    app = pg.mkQApp("Front d'onde")

    # --- Calcul -------------------------------------------------------
    X, Y, R, masque = pupille(200)
    I1, I2, I3, I4 = interferogrammes(front_d_onde_simule(X, Y, R), masque)
    W = derouler(phase_4_pas(I1, I2, I3, I4), masque) / (2 * np.pi)   # en λ
    #W = retirer_piston_tilt(W, X, Y, masque)

    ### REAL DATA
    from lensepy.optics.zygo import DataSet, PhaseModel
    from matplotlib import pyplot as plt
    nb_of_images_per_set = 5
    file_path = '../../../../lensepy-data/optics/zygo/test4.mat'
    data_set = DataSet()
    data_set.load_images_set_from_file(file_path)
    data_set.load_masks_from_file(file_path)

    phase_test = PhaseModel(data_set)

    ## Test class
    phase_test.prepare_data()

    if phase_test.process_wrapped_phase():
        print('Wrapped Phase OK')
    wrapped = phase_test.get_wrapped_phase()
    if phase_test.process_unwrapped_phase():
        print('Unwrapped Phase OK')
    unwrapped = phase_test.get_unwrapped_phase()
    mask = phase_test.get_mask()


    # --- Affichage ----------------------------------------------------
    fen = QtWidgets.QWidget()
    fen.setWindowTitle("Front d'onde (phase-shifting)")
    w2d = Wavefront2D('Test', colormap="viridis", subsample=1)
    w3d = Wavefront3D('Test', colormap="viridis", subsample=4,
                      disp_cmap=False)

    combo = QtWidgets.QComboBox()
    combo.addItems(["viridis", "inferno", "plasma", "magma", "cividis"])
    spin = QtWidgets.QSpinBox()
    spin.setRange(1, 10)
    spin.setValue(4)
    spin.setPrefix("sous-éch. 3D : ")
    chk = QtWidgets.QCheckBox("Zoom synchronisé")
    chk.setChecked(True)
    btn = QtWidgets.QPushButton("Réinitialiser la vue")

    combo.currentTextChanged.connect(w2d.set_colormap)
    combo.currentTextChanged.connect(w3d.set_colormap)
    spin.valueChanged.connect(w3d.set_subsample)

    barre = QtWidgets.QHBoxLayout()
    barre.addWidget(QtWidgets.QLabel("Colormap :"))
    barre.addWidget(combo)
    barre.addWidget(spin)
    barre.addWidget(chk)
    barre.addWidget(btn)
    barre.addStretch()

    centre = QtWidgets.QHBoxLayout()
    centre.addWidget(w2d, stretch=1)
    centre.addWidget(w3d, stretch=1)

    lay = QtWidgets.QVBoxLayout(fen)
    lay.addLayout(barre)
    lay.addLayout(centre, stretch=1)

    lien = ViewLink(w2d, w3d)                 # garder la référence !
    chk.toggled.connect(lien.set_enabled)
    btn.clicked.connect(lambda: w2d.plot.autoRange())   # la vue 3D suit

    w2d.set_data(unwrapped, mask) #, X, Y)
    w3d.set_data(unwrapped, mask) #, X, Y)

    fen.resize(1500, 780)
    fen.show()
    sys.exit(app.exec())