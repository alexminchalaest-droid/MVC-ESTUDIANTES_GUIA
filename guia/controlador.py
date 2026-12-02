class ControladorFerreteria:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista
        self.vista.btn_guardar.clicked.connect(self.registrar_producto)
        self.vista.btn_limpiar.clicked.connect(self.vista.limpiar)
        self.vista.btn_vender.clicked.connect(self.vender)
        self.vista.btn_anular.clicked.connect(self.anular_ultima_venta)
        self.actualizar_productos()

    def actualizar_productos(self):
        self.vista.mostrar_productos(self.modelo.productos)
        hay_ventas_activas = any(
            venta.estado == "Activa" for venta in self.modelo.ventas
        )
        self.vista.btn_anular.setEnabled(hay_ventas_activas)

    def registrar_producto(self):
        nombre, precio, stock, errores = self.vista.datos_producto()
        if errores:
            self.vista.mostrar_estado("Revise los campos marcados en rojo.")
            return
        try:
            producto = self.modelo.registrar(nombre, precio, stock)
        except ValueError as error:
            self.vista.mostrar_aviso("No se pudo registrar el producto", str(error))
            return
        self.actualizar_productos()
        self.vista.limpiar()
        self.vista.mostrar_estado(f"Producto registrado con código {producto.codigo}.")

    def vender(self):
        codigo = self.vista.codigo_producto_seleccionado()
        if codigo is None:
            self.vista.mostrar_estado("Seleccione un producto de la tabla.")
            return
        try:
            venta = self.modelo.vender(codigo, self.vista.spin_cantidad.value())
        except ValueError as error:
            self.vista.mostrar_aviso("No se pudo completar la venta", str(error))
            return
        self.actualizar_productos()
        self.vista.mostrar_estado(
            f"Venta N.º {venta.numero} registrada por ${venta.total:.2f}."
        )

    def anular_ultima_venta(self):
        ventas_activas = [
            venta for venta in self.modelo.ventas if venta.estado == "Activa"
        ]
        if not ventas_activas:
            self.vista.mostrar_estado("No hay ventas activas para anular.")
            self.actualizar_productos()
            return

        venta = max(ventas_activas, key=lambda registro: registro.numero)
        if not self.vista.confirmar(
            "Confirmar anulación",
            f"¿Anular la venta N.º {venta.numero} de {venta.cantidad} unidades?",
        ):
            return
        try:
            self.modelo.anular(venta.numero)
        except ValueError as error:
            self.vista.mostrar_aviso("No se pudo anular la venta", str(error))
            return
        self.actualizar_productos()
        self.vista.mostrar_estado(
            f"Venta N.º {venta.numero} anulada; "
            f"se devolvieron {venta.cantidad} unidades."
        )
