import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from controlador import ControladorFerreteria
from modelo import Ferreteria
from vista import VentanaFerreteria


CARPETA = Path(__file__).resolve().parent


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet((CARPETA / "estilo.qss").read_text(encoding="utf-8"))
    modelo = Ferreteria()
    vista = VentanaFerreteria()
    controlador = ControladorFerreteria(modelo, vista)
    vista.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
