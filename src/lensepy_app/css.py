__all__ = [
    'LAMBDA', 'BLUE_IOGS', 'ORANGE_IOGS', 'GREEN_IOGS', 'RED_IOGS',
    'STYLE_H1', 'STYLE_H2', 'STYLE_H3', 'NO_STYLE',
    'STYLE_L', 'STYLE_T', 'STYLE_LINEEDIT',
    'STYLE_CHECKBOX', 'GAUGE_BG', 'LABEL_BG', 'IMAGE_BG', 'IMAGE_INTRO_BG',
    'IMAGE_TEXT', 'STYLE_COMBOBOX', 'MESSAGE_BOX',
    'styleL', 'styleT', 'styleL_s', 'styleT_s',
    'INACTIVATED_BUTTON', 'ACTIVATED_BUTTON', 'DISABLED_BUTTON',
    'BUTTON_HEIGHT', 'OPTIONS_BUTTON_HEIGHT', 'StyleSheet'
]

#### Style Sheet for LEnsE API

# Symbols
LAMBDA = '\u03BB'

# Colors
# ------
BLUE_IOGS = '#0A3250'
ORANGE_IOGS = '#FF960A'
GREEN_IOGS = (0, 180, 0)
RED_IOGS = '#EE0000'
WHITE = '#000000'
GRAY = '#727272'
BLACK = '#FFFFFF'

# Styles
# ------
STYLE_H1 = {
    'WHITE': {
        'CLASSIC': f"font-size:20px; padding:0px; color:{BLUE_IOGS};font-weight: bold;",
        'LITE': f"font-size:16px; padding:0px; color:{BLUE_IOGS};font-weight: bold;"
    },
    'BLACK':{
        'CLASSIC': f"font-size:20px; padding:0px; color:{ORANGE_IOGS};font-weight: bold;",
        'LITE': f"font-size:16px; padding:0px; color:{ORANGE_IOGS};font-weight: bold;"
    }
}
STYLE_H2 = {
    'WHITE': {
        'CLASSIC': f"font-size:18px; padding:0px; color:{BLUE_IOGS}; font-weight: bold;",
        'LITE': f"font-size:14px; padding:0px; color:{BLUE_IOGS};font-weight: bold;"
    },
    'BLACK': {
        'CLASSIC': f"font-size:18px; padding:0px; color:white; font-weight: bold; background-color:black;",
        'LITE': f"font-size:14px; padding:0px; color:white;font-weight: bold; background-color:black;"
    }
}
STYLE_H3 = {
    'WHITE': {
        'CLASSIC': f"font-size:16px; padding:0px; color:{BLUE_IOGS};",
        'LITE': f"font-size:12px; padding:0px; color:{BLUE_IOGS};"
    },
    'BLACK': {
        'CLASSIC': f"font-size:16px; padding:0px; color:white; background-color:black;",
        'LITE': f"font-size:12px; padding:0px; color:white; background-color:black;"
    }
}
NO_STYLE = {
    'CLASSIC': f"background-color:{GRAY}; color:{BLACK}; font-size:14px;",
    'LITE': f"background-color:{GRAY}; color:{BLACK}; font-size:12px;"
}
STYLE_L = {
    'WHITE': {
        'CLASSIC': f"font-size:14px; padding:0px; color:{ORANGE_IOGS}; "
                   f"font-weight: bold;",
        'LITE': f"font-size:10px; padding:0px; color:{ORANGE_IOGS}; "
                f"font-weight: bold;"
    },
    'BLACK': {
        'CLASSIC': f"font-size:14px; padding:0px; color:{ORANGE_IOGS}; "
                   f"font-weight: bold;",
        'LITE': f"font-size:10px; padding:0px; color:{ORANGE_IOGS}; "
                f"font-weight: bold;"
    },
}
STYLE_T = {
    'WHITE': {
        'CLASSIC': f"font-size:14px; padding:5px; font-weight: bold; "
                   f"background-color: white;",
        'LITE': f"font-size:10px; padding:2px; font-weight: bold; "
                f"background-color: white;"
    },
    'BLACK': {
        'CLASSIC': f"font-size:14px; padding:5px; font-weight: bold; "
                   f"background-color: #1d2327; color:white;",
        'LITE': f"font-size:10px; padding:2px; font-weight: bold; "
                f"background-color: #1d2327; color:white;"
    },
}

'''
<a href="https://www.flaticon.com/free-icons/tick" title="tick icons">
Tick icons created by Octopocto - Flaticon</a>
'''
style_checkbox_white = ("""
    QCheckBox {
        spacing: 5px;
        padding: 2px;
    }
    QCheckBox::indicator {
        width: 12px;
        height: 12px;
        border-radius: 3px;
        border: 1px solid lightgray;
        background-color: lightgray;
    }
    QCheckBox::indicator:checked {
        background-color: #FF960A;
        border: 1px solid #FF960A;
        image: url("./_assets/check-mark.png");
    }
    QCheckBox::indicator:hover {
        border: 1px solid #0A3250;
    }
    QCheckBox:disabled {
        color: #727272;
    }
""")
style_checkbox_black = ("""
    QCheckBox {
        color: white;
        spacing: 5px;
        padding: 2px;
    }
    QCheckBox::indicator {
        width: 12px;
        height: 12px;
        border-radius: 3px;
        border: 1px solid lightgray;
        background-color: lightgray;
    }
    QCheckBox::indicator:checked {
        background-color: #FF960A;
        border: 1px solid #FF960A;
        image: url("./_assets/check-mark.png");
    }
    QCheckBox::indicator:hover {
        border: 1px solid #0A3250;
    }
    QCheckBox:disabled {
        color: #727272;
    }
""")

combo_box_black = ("""
    QComboBox {
        color: white;
        background-color: black;
        border: 1px solid gray;
        padding: 4px;
    }
    QComboBox:hover {
        border: 2px solid #FF960A;
        background-color: #FF960A;
    }
    QComboBox QAbstractItemView {
        color: lightgray;
        background-color: black;
        selection-color: white;
        selection-background-color: #0078D7;
    }
    QComboBox QAbstractItemView::item:selected {
        background-color: #FF960A;
        color: black;
    }
""")

combo_box_default = ("""
           /* 1. Le style du ComboBox fermé */
            QComboBox {
                border: 2px solid #4CAF50;
                border-radius: 5px;
                padding: 5px;
                background-color: white;
                color: #333;
                font-size: 14px;
            }

            /* Changement de couleur quand on survole le ComboBox fermé */
            QComboBox:hover {
                border: 2px solid #81C784;
                background-color: #f9f9f9;
            }

            /* Style de la flèche (le bouton de drop-down) */
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid #ccc;
            }

            /* 2. Le style de la LISTE déroulante (le menu qui s'ouvre) */
            QComboBox QAbstractItemView {
                border: 2px solid #4CAF50;
                selection-background-color: #4CAF50; /* Couleur de fond lors du choix */
                selection-color: white;               /* Couleur du texte lors du choix */
                background-color: white;
                outline: none;
            }

            /* Style d'un élément spécifique au survol dans la liste */
            QComboBox QAbstractItemView::item:hover {
                background-color: #E8F5E9;
                color: #2E7D32;
            }

            /* Style de l'élément actuellement sélectionné dans la liste */
            QComboBox QAbstractItemView::item:selected {
                background-color: #4CAF50;
                color: white;
            }
""")

combo_box_white = ("""
    QComboBox {
        color: black;
        border: 1px solid gray;
        padding: 4px;
    }
    QComboBox QAbstractItemView {
        color: gray;
    }
""")

GAUGE_BG = {
    'WHITE': 'white',
    'BLACK': '#1d2327',
}
LABEL_BG = {
    'WHITE': 'white',
    'BLACK': '#1d2327',
}
IMAGE_BG = {
    'WHITE': 'white',
    'BLACK': '#1d2327',
}
IMAGE_TEXT = {
    'WHITE': '#1d2327',
    'BLACK': 'white',
}
IMAGE_INTRO_BG = {
    'WHITE': 'white',
    'BLACK': 'black',
}

STYLE_LINEEDIT = {
    'FONT': {
        'CLASSIC': "font-size:14px; padding:0px;",
        'LITE':    "font-size:10px; padding:0px;",
    },

    'WHITE': {
        'NORMAL': f"color:{BLUE_IOGS}; background-color:white; border:1px solid #ccc;",
        'FOCUS':  "background-color:#f0f6ff; border:1px solid #0078d7;",
        'DISABLED': "color:#999; background-color:#eee; border:1px solid #ddd;",
    },

    'BLACK': {
        'NORMAL': "color:white; background-color:#222; border:1px solid #555;",
        'FOCUS':  "background-color:#333; border:1px solid #4da3ff;",
        'DISABLED': "color:#777; background-color:#181818; border:1px solid #333;",
    }
}

STYLE_CHECKBOX = {
    'WHITE': {
        'CLASSIC': style_checkbox_white,
        'LITE': style_checkbox_white,
    },
    'BLACK': {
        'CLASSIC': style_checkbox_black,
        'LITE': style_checkbox_black,
    }
}
STYLE_COMBOBOX = {
    'WHITE': {
        'CLASSIC': combo_box_white,
        'LITE': combo_box_white,
    },
    'BLACK': {
        'CLASSIC': combo_box_black,
        'LITE': combo_box_black,
    }
}
styleCheckbox = f"font-size: 14px; padding: 3px; color: {BLUE_IOGS}; font-weight: normal;"
styleL = f"font-size:14px; padding:0px; color:{ORANGE_IOGS}; font-weight: bold;"
styleT = f"font-size:14px; padding:5px; font-weight: bold; background-color: white;"
styleL_s = f"font-size:10px; padding:0px; color:{ORANGE_IOGS}; font-weight: bold;"
styleT_s = f"font-size:10px; padding:2px; font-weight: bold; background-color: white;"


DISABLED_BUTTON = {
    'WHITE': {
        'CLASSIC': f"background-color:{GRAY}; color:{BLACK}; font-size:14px; border-radius: 10px;",
        'LITE': f"background-color:{GRAY}; color:{BLACK}; font-size:10px; border-radius: 10px;"
    },
    'BLACK': {
        'CLASSIC': f"background-color:{GRAY}; color:{WHITE}; font-size:14px; border-radius: 10px;",
        'LITE': f"background-color:{GRAY}; color:{WHITE}; font-size:10px; border-radius: 10px;"
    }
}
INACTIVATED_BUTTON = {
    'WHITE': {
        'CLASSIC': f"background-color:{BLUE_IOGS}; color:white; font-size:14px; font-weight:bold; border-radius: 10px;",
        'LITE': f"background-color:{BLUE_IOGS}; color:white; font-size:10px; border-radius: 10px;"
    },
    'BLACK': {
        'CLASSIC': f"background-color:{BLUE_IOGS}; color:white; font-size:14px; font-weight:bold; border-radius: 10px;",
        'LITE': f"background-color:{BLUE_IOGS}; color:white; font-size:10px; border-radius: 10px;"
    }
}
ACTIVATED_BUTTON = {
    'WHITE': {
        'CLASSIC': f"background-color:{ORANGE_IOGS}; color:white; font-size:14px; font-weight:bold; border-radius: 10px;",
        'LITE': f"background-color:{ORANGE_IOGS}; color:white; font-size:10px; font-weight:bold; border-radius: 10px;"
    },
    'BLACK': {
        'CLASSIC': f"background-color:{ORANGE_IOGS}; color:white; font-size:14px; font-weight:bold; border-radius: 10px;",
        'LITE': f"background-color:{ORANGE_IOGS}; color:white; font-size:10px; font-weight:bold; border-radius: 10px;"
    }
}

BUTTON_HEIGHT = {   #px
    'WHITE': {'CLASSIC': 37, 'LITE': 22},
    'BLACK': {'CLASSIC': 37, 'LITE': 22},
}
OPTIONS_BUTTON_HEIGHT = {   #px
    'WHITE': {'CLASSIC': 18, 'LITE': 14},
    'BLACK': {'CLASSIC': 18, 'LITE': 14},
}

StyleSheet = '''
#IOGSProgressBar {
    text-align: center;
    color: white;
    width: 10px; 
    min-height: 16px;
    max-height: 16px;
    border-radius: 6px;
}
#IOGSProgressBar::chunk {
    border-radius: 6px;
    background-color: #FF960A;
}
'''


MESSAGE_BOX = {
    'WHITE':
"""
    QMessageBox {
        background-color: #2b2b2b; 
    }
    QLabel { 
        color: white; 
        font-size: 14px; 
    }
    QPushButton { 
        background-color: #444; 
        color: white; 
        border: 1px solid #666; 
        padding: 5px; 
    }
    QPushButton:hover { 
        background-color: #555; 
    }
""",
    'BLACK':
"""
    QMessageBox {
        background-color: #2b2b2b; 
    }
    QLabel { 
        color: white; 
        font-size: 14px; 
    }
    QPushButton { 
        background-color: #444; 
        color: white; 
        border: 1px solid #666; 
        padding: 5px; 
    }
    QPushButton:hover { 
        background-color: #555; 
    }
"""
}

def progress_bar_color(bg_color, fg_color):
    css_text = (f'QProgressBar {{ border: 2px solid #444;'
                f'border-radius: 5px; background-color: {bg_color};'
                f'color: white; }}'
                f' QProgressBar::chunk {{ background-color: {fg_color};'
                f'border-radius: 3px; }}')
    return css_text


if __name__ == '__main__':
    import sys
    from PyQt6.QtWidgets import (
        QApplication,
        QWidget, QLabel, QVBoxLayout, QPushButton, QCheckBox, QComboBox,
)
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QPalette, QColor

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(10, 10, 10))
    palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Base, QColor(0, 0, 0))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
    palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Button, QColor(55, 55, 55))
    palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.white)

    class MainWindow(QWidget):
        def __init__(self, theme='WHITE', size='CLASSIC'):
            super().__init__()
            if theme != 'WHITE':
                self.setPalette(palette)
            layout = QVBoxLayout()
            self.setLayout(layout)
            self.setWindowTitle('lensepy-app')
            self.label_H1 = QLabel('Test H1')
            self.label_H1.setStyleSheet(STYLE_H1[theme][size])
            layout.addWidget(self.label_H1)

            self.label_H2 = QLabel('Test H2')
            self.label_H2.setStyleSheet(STYLE_H2[theme][size])
            layout.addWidget(self.label_H2)

            self.label_H3 = QLabel('Test H3')
            self.label_H3.setStyleSheet(STYLE_H3[theme][size])
            layout.addWidget(self.label_H3)

            self.button_activ = QPushButton('Activated')
            self.button_activ.setStyleSheet(ACTIVATED_BUTTON[theme][size])
            self.button_activ.setFixedHeight(BUTTON_HEIGHT[theme][size])
            layout.addWidget(self.button_activ)

            self.button_activ = QPushButton('In Activated')
            self.button_activ.setStyleSheet(INACTIVATED_BUTTON[theme][size])
            self.button_activ.setFixedHeight(BUTTON_HEIGHT[theme][size])
            layout.addWidget(self.button_activ)

            self.button_activ = QPushButton('Disabled')
            self.button_activ.setStyleSheet(DISABLED_BUTTON[theme][size])
            self.button_activ.setFixedHeight(BUTTON_HEIGHT[theme][size])
            layout.addWidget(self.button_activ)

            self.checkbox = QCheckBox('Checkbox')
            self.checkbox.setStyleSheet(STYLE_CHECKBOX[theme][size])
            layout.addWidget(self.checkbox)

            self.checkboxD = QCheckBox('Checkbox Disabled')
            self.checkboxD.setStyleSheet(STYLE_CHECKBOX[theme][size])
            self.checkboxD.setEnabled(False)
            layout.addWidget(self.checkboxD)

            self.checkboxC = QCheckBox('Checkbox Checked')
            self.checkboxC.setStyleSheet(STYLE_CHECKBOX[theme][size])
            self.checkboxC.setChecked(True)
            layout.addWidget(self.checkboxC)

            self.combobox = QComboBox()
            self.combobox.addItems(['Essai 1', 'Essai 2'])
            layout.addWidget(self.combobox)

    app = QApplication(sys.argv)
    widget = MainWindow(theme='WHITE')
    widget.setMinimumWidth(300)
    widget2 = MainWindow(theme='BLACK')
    widget2.setMinimumWidth(300)
    widget.show()
    widget2.show()
    sys.exit(app.exec())