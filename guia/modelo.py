from datetime import date
from pathlib import Path


CARPETA = Path(__file__).resolve().parent
ARCHIVO_PRODUCTOS = CARPETA / "productos.txt"
ARCHIVO_VENTAS = CARPETA / "ventas.txt"


class Producto:
    def __init__(self, codigo, nombre, precio, stock):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.stock = stock

    def como_lista(self):
        return [str(self.codigo), self.nombre, f"${self.precio:.2f}", str(self.stock)]


class Venta:
    def __init__(self, numero, codigo_producto, cantidad, total, fecha, estado):
        self.numero = numero
        self.codigo_producto = codigo_producto
        self.cantidad = cantidad
        self.total = total
        self.fecha = fecha
        self.estado = estado

    def como_lista(self):
        return [
            str(self.numero),
            str(self.codigo_producto),
            str(self.cantidad),
            f"${self.total:.2f}",
            self.fecha,
            self.estado,
        ]


class Ferreteria:
    def __init__(
        self,
        archivo_productos=ARCHIVO_PRODUCTOS,
        archivo_ventas=ARCHIVO_VENTAS,
    ):
        self.archivo_productos = Path(archivo_productos)
        self.archivo_ventas = Path(archivo_ventas)
        self.productos = []
        self.ventas = []
        self.cargar()

    def registrar(self, nombre, precio, stock):
        nombre = nombre.strip()
        if not nombre or "," in nombre:
            raise ValueError("El nombre es obligatorio y no debe tener comas.")
        if precio <= 0:
            raise ValueError("El precio debe ser mayor que cero.")
        if not isinstance(stock, int) or isinstance(stock, bool) or stock < 0:
            raise ValueError("El stock debe ser un entero no negativo.")

        codigo = max((producto.codigo for producto in self.productos), default=0) + 1
        producto = Producto(codigo, nombre, precio, stock)
        self.productos.append(producto)
        self.guardar()
        return producto

    def buscar_por_codigo(self, codigo):
        return next(
            (producto for producto in self.productos if producto.codigo == codigo),
            None,
        )

    def buscar(self, nombre):
        nombre = nombre.strip().lower()
        return [
            producto
            for producto in self.productos
            if nombre in producto.nombre.lower()
        ]

    def vender(self, codigo, cantidad):
        if (
            not isinstance(cantidad, int)
            or isinstance(cantidad, bool)
            or cantidad <= 0
        ):
            raise ValueError("La cantidad debe ser un entero mayor que cero.")

        producto = self.buscar_por_codigo(codigo)
        if producto is None:
            raise ValueError(f"No existe el producto con código {codigo}.")
        if cantidad > producto.stock:
            raise ValueError(f"Solo hay {producto.stock} unidades disponibles.")

        total = producto.precio * cantidad
        if cantidad >= 10:
            total *= 0.90
        numero = max((venta.numero for venta in self.ventas), default=0) + 1
        venta = Venta(
            numero,
            codigo,
            cantidad,
            round(total, 2),
            str(date.today()),
            "Activa",
        )
        producto.stock -= cantidad
        self.ventas.append(venta)
        self.guardar()
        return venta

    def anular(self, numero):
        for venta in self.ventas:
            if venta.numero == numero:
                if venta.estado != "Activa":
                    raise ValueError("La venta ya está anulada.")
                venta.estado = "Anulada"
                producto = self.buscar_por_codigo(venta.codigo_producto)
                if producto is not None:
                    producto.stock += venta.cantidad
                self.guardar()
                return venta
        raise ValueError(f"No existe la venta número {numero}.")

    def reporte(self):
        activas = [venta for venta in self.ventas if venta.estado == "Activa"]
        anuladas = [venta for venta in self.ventas if venta.estado == "Anulada"]
        return {
            "productos": len(self.productos),
            "unidades_stock": sum(producto.stock for producto in self.productos),
            "ventas_activas": len(activas),
            "ventas_anuladas": len(anuladas),
            "total_vendido": round(sum(venta.total for venta in activas), 2),
            "stock_bajo": [producto for producto in self.productos if producto.stock < 5],
        }

    def guardar(self):
        self.archivo_productos.parent.mkdir(parents=True, exist_ok=True)
        self.archivo_ventas.parent.mkdir(parents=True, exist_ok=True)
        with self.archivo_productos.open("w", encoding="utf-8", newline="") as archivo:
            for producto in self.productos:
                archivo.write(
                    f"{producto.codigo},{producto.nombre},"
                    f"{producto.precio:.2f},{producto.stock}\n"
                )
        with self.archivo_ventas.open("w", encoding="utf-8", newline="") as archivo:
            for venta in self.ventas:
                archivo.write(
                    f"{venta.numero},{venta.codigo_producto},"
                    f"{venta.cantidad},{venta.total:.2f},"
                    f"{venta.fecha},{venta.estado}\n"
                )

    def cargar(self):
        if self.archivo_productos.exists():
            with self.archivo_productos.open("r", encoding="utf-8") as archivo:
                for numero_linea, linea in enumerate(archivo, start=1):
                    if not linea.strip():
                        continue
                    datos = linea.rstrip("\r\n").split(",")
                    if len(datos) != 4:
                        raise ValueError(
                            f"Registro inválido en {self.archivo_productos.name}, "
                            f"línea {numero_linea}."
                        )
                    try:
                        codigo = int(datos[0])
                        precio = float(datos[2])
                        stock = int(datos[3])
                    except ValueError as error:
                        raise ValueError(
                            f"Registro inválido en {self.archivo_productos.name}, "
                            f"línea {numero_linea}."
                        ) from error
                    nombre = datos[1].strip()
                    if codigo <= 0 or not nombre or precio <= 0 or stock < 0:
                        raise ValueError(
                            f"Registro inválido en {self.archivo_productos.name}, "
                            f"línea {numero_linea}."
                        )
                    self.productos.append(Producto(codigo, nombre, precio, stock))
        else:
            self.productos = [
                Producto(1, "Martillo", 8.50, 20),
                Producto(2, "Caja de clavos", 2.25, 50),
                Producto(3, "Cinta métrica", 4.00, 15),
            ]

        if self.archivo_ventas.exists():
            with self.archivo_ventas.open("r", encoding="utf-8") as archivo:
                for numero_linea, linea in enumerate(archivo, start=1):
                    if not linea.strip():
                        continue
                    datos = linea.rstrip("\r\n").split(",")
                    if len(datos) != 6:
                        raise ValueError(
                            f"Registro inválido en {self.archivo_ventas.name}, "
                            f"línea {numero_linea}."
                        )
                    try:
                        numero = int(datos[0])
                        codigo_producto = int(datos[1])
                        cantidad = int(datos[2])
                        total = float(datos[3])
                    except ValueError as error:
                        raise ValueError(
                            f"Registro inválido en {self.archivo_ventas.name}, "
                            f"línea {numero_linea}."
                        ) from error
                    fecha = datos[4].strip()
                    estado = datos[5].strip()
                    if (
                        numero <= 0
                        or codigo_producto <= 0
                        or cantidad <= 0
                        or total < 0
                        or not fecha
                        or estado not in ("Activa", "Anulada")
                    ):
                        raise ValueError(
                            f"Registro inválido en {self.archivo_ventas.name}, "
                            f"línea {numero_linea}."
                        )
                    self.ventas.append(
                        Venta(
                            numero,
                            codigo_producto,
                            cantidad,
                            total,
                            fecha,
                            estado,
                        )
                    )

        if not self.archivo_productos.exists() or not self.archivo_ventas.exists():
            self.guardar()
