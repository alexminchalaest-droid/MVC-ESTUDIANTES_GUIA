from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import QLocale, Qt
from PyQt6.QtGui import QDoubleValidator, QIntValidator, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QMainWindow,
    QMessageBox,
    QTableWidgetItem,
)


CARPETA = Path(__file__).resolve().parent


class VentanaFerreteria(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(CARPETA / "ventana_ferreteria.ui"), self)
        validador_precio = QDoubleValidator(0.01, 999999.99, 2, self)
        validador_precio.setLocale(QLocale.c())
        self.txt_precio.setValidator(validador_precio)
        self.txt_stock.setValidator(QIntValidator(0, 999999, self))
        self.spin_cantidad.setMinimum(1)
        self.spin_cantidad.setMaximum(999999)
        self._preparar_tabla(
            self.tabla_productos,
            ["Código", "Producto", "Precio", "Stock"],
        )
        self.btn_anular.setEnabled(False)
        logo = QPixmap(str(CARPETA / "logo.svg"))
        if not logo.isNull():
            self.lbl_logo.setPixmap(
                logo.scaled(
                    92,
                    68,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

    @staticmethod
    def _preparar_tabla(tabla, encabezados):
        tabla.setColumnCount(len(encabezados))
        tabla.setHorizontalHeaderLabels(encabezados)
        tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tabla.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tabla.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabla.verticalHeader().setVisible(False)
        tabla.horizontalHeader().setStretchLastSection(True)

    def datos_producto(self):
        nombre = self.txt_nombre.text().strip()
        precio = self.txt_precio.text().strip()
        stock = self.txt_stock.text().strip()
        campos_error = []
        if not nombre or "," in nombre:
            campos_error.append("nombre")
        try:
            precio_numero = float(precio)
        except ValueError:
            precio_numero = 0
            campos_error.append("precio")
        try:
            stock_numero = int(stock)
        except ValueError:
            stock_numero = -1
            campos_error.append("stock")
        self.marcar_errores(campos_error)
        return nombre, precio_numero, stock_numero, campos_error

    def mostrar_productos(self, productos):
        self.tabla_productos.setRowCount(0)
        for producto in productos:
            fila = self.tabla_productos.rowCount()
            self.tabla_productos.insertRow(fila)
            for columna, valor in enumerate(producto.como_lista()):
                item = QTableWidgetItem(valor)
                if columna == 0:
                    item.setData(Qt.ItemDataRole.UserRole, producto.codigo)
                self.tabla_productos.setItem(fila, columna, item)
        self.lbl_total_productos.setText(f"{len(productos)} productos")

    def codigo_producto_seleccionado(self):
        fila = self.tabla_productos.currentRow()
        if fila < 0:
            return None
        item = self.tabla_productos.item(fila, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def limpiar(self):
        self.txt_nombre.clear()
        self.txt_precio.clear()
        self.txt_stock.clear()
        self.marcar_errores([])

    def marcar_errores(self, campos):
        for nombre, caja in (
            ("nombre", self.txt_nombre),
            ("precio", self.txt_precio),
            ("stock", self.txt_stock),
        ):
            caja.setProperty("error", nombre in campos)
            caja.style().unpolish(caja)
            caja.style().polish(caja)

    def confirmar(self, titulo, mensaje):
        respuesta = QMessageBox.question(
            self,
            titulo,
            mensaje,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return respuesta == QMessageBox.StandardButton.Yes

    def mostrar_aviso(self, titulo, mensaje):
        QMessageBox.warning(self, titulo, mensaje)

    def mostrar_estado(self, mensaje, tiempo=6000):
        self.statusbar.showMessage(mensaje, tiempo)
