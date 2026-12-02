from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QRegularExpressionValidator
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
)

from modelo import ESTADOS_CIVILES


CARPETA = Path(__file__).resolve().parent


class VentanaRegistro(QMainWindow):
    cajas = {
        "nombre": "txt_nombre",
        "apellido": "txt_apellido",
        "cedula": "txt_cedula",
        "celular": "txt_celular",
        "direccion": "txt_direccion",
        "estado_civil": "cmb_estado_civil",
    }

    def __init__(self):
        super().__init__()
        uic.loadUi(str(CARPETA / "ventana_registro.ui"), self)
        self.setWindowTitle("TEC Azuay - Sistema de Registro")
        self.txt_nombre.setPlaceholderText("Ej.: María José")
        self.txt_apellido.setPlaceholderText("Ej.: Pérez Ordóñez")
        self.txt_cedula.setPlaceholderText("10 dígitos")
        self.txt_celular.setPlaceholderText("Ej.: 0991234567")
        self.txt_direccion.setPlaceholderText("Ej.: Av. Huayna Cápac, Cuenca")
        validador_diez_digitos = QRegularExpressionValidator(
            QRegularExpression(r"\d{0,10}"), self
        )
        self.txt_cedula.setValidator(validador_diez_digitos)
        self.txt_celular.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"\d{0,10}"), self)
        )
        self.cmb_estado_civil.addItem("Seleccione…")
        self.cmb_estado_civil.addItems(ESTADOS_CIVILES)
        self.tabla.setHorizontalHeaderLabels(
            ["Nombres", "Apellidos", "Cédula", "Celular", "Dirección", "Estado civil", "Género"]
        )
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.btn_eliminar.setEnabled(False)
        self.tabla.itemSelectionChanged.connect(
            lambda: self.btn_eliminar.setEnabled(self.fila_seleccionada() >= 0)
        )
        logo = QPixmap(str(CARPETA / "logo.png"))
        if not logo.isNull():
            self.label_5.setPixmap(
                logo.scaled(
                    100,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

    def datos_formulario(self):
        if self.rb_masculino.isChecked():
            genero = "Masculino"
        elif self.rb_femenino.isChecked():
            genero = "Femenino"
        else:
            genero = ""
        estado = self.cmb_estado_civil.currentText()
        if estado == "Seleccione…":
            estado = ""
        return {
            "nombre": self.txt_nombre.text(),
            "apellido": self.txt_apellido.text(),
            "cedula": self.txt_cedula.text(),
            "celular": self.txt_celular.text(),
            "direccion": self.txt_direccion.text(),
            "estado_civil": estado,
            "genero": genero,
            "acepta_terminos": self.chk_terminos.isChecked(),
        }

    def mostrar_estudiantes(self, estudiantes):
        self.tabla.setRowCount(0)
        for estudiante in estudiantes:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)
            for columna, valor in enumerate(estudiante.como_lista()):
                self.tabla.setItem(fila, columna, QTableWidgetItem(str(valor)))
        self.mostrar_estado(f"Total: {len(estudiantes)} estudiantes")

    def marcar_errores(self, campos):
        campos = set(campos)
        for nombre, atributo in self.cajas.items():
            caja = getattr(self, atributo)
            caja.setProperty("error", nombre in campos)
            caja.style().unpolish(caja)
            caja.style().polish(caja)
        self.grupo_genero.setProperty("error", "genero" in campos)
        self.grupo_genero.style().unpolish(self.grupo_genero)
        self.grupo_genero.style().polish(self.grupo_genero)
        self.chk_terminos.setProperty("error", "terminos" in campos)
        self.chk_terminos.style().unpolish(self.chk_terminos)
        self.chk_terminos.style().polish(self.chk_terminos)

    def limpiar(self):
        for atributo in (
            "txt_nombre",
            "txt_apellido",
            "txt_cedula",
            "txt_celular",
            "txt_direccion",
        ):
            getattr(self, atributo).clear()
        self.cmb_estado_civil.setCurrentIndex(0)
        self.rb_masculino.setAutoExclusive(False)
        self.rb_femenino.setAutoExclusive(False)
        self.rb_masculino.setChecked(False)
        self.rb_femenino.setChecked(False)
        self.rb_masculino.setAutoExclusive(True)
        self.rb_femenino.setAutoExclusive(True)
        self.chk_terminos.setChecked(False)
        self.marcar_errores([])

    def fila_seleccionada(self):
        filas = self.tabla.selectionModel().selectedRows()
        return filas[0].row() if filas else -1

    def confirmar(self, texto):
        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            texto,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return respuesta == QMessageBox.StandardButton.Yes

    def mostrar_aviso(self, titulo, mensaje):
        QMessageBox.warning(self, titulo, mensaje)

    def mostrar_estado(self, mensaje, tiempo=5000):
        self.statusbar.showMessage(mensaje, tiempo)
