__all__ = [
    'objects',
    "qobject_to_widget",
    "RectangleDisplayWidget", "HistogramWidget",
    "CameraParamsWidget"
]

from .histogram_widget import *
from .image_display_widget import *
from .xy_multi_chart_widget import *
from .camera_widget import *
from .surface_2D_view import *
from .double_3d_view import Surface3DView
from .wavefront_2D3D_view import Wavefront3D, Wavefront2D, ViewLink
from .surface2D import Surface2D
from .surface3D import Surface3D
from .image_cross_sections import ImageCrossSections
from PyQt6.QtWidgets import QWidget, QHBoxLayout
from PyQt6.QtCore import Qt

def qobject_to_widget(obj) -> QWidget:
    """Include a graphical element (from PyQt6) in a QWidget.
    :param obj: Graphical element to transform.
    :return: QWidget object containing the graphical element. Center.
    """
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.addWidget(obj)
    layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.setContentsMargins(0, 0, 0, 0)
    return container