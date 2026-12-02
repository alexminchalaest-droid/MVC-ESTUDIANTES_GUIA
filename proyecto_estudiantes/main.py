import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from controlador import ControladorRegistro
from modelo import RegistroEstudiantes
from vista import VentanaRegistro


CARPETA = Path(__file__).resolve().parent


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    estilos = (CARPETA / "estilo.qss").read_text(encoding="utf-8")
    estilos += (
        "\nQMessageBox { background-color: #FFFFFF; color: #1F2433; }\n"
        "QMessageBox QLabel { background-color: #FFFFFF; color: #1F2433; }\n"
    )
    app.setStyleSheet(estilos)
    registro = RegistroEstudiantes(CARPETA / "registros.csv")
    vista = VentanaRegistro()
    controlador = ControladorRegistro(vista, registro)
    vista.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
