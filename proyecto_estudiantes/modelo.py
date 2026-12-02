import csv
from pathlib import Path


ESTADOS_CIVILES = [
    "Soltero/a",
    "Casado/a",
    "Divorciado/a",
    "Viudo/a",
    "Unión de hecho",
]


class Estudiante:
    def __init__(
        self,
        nombre,
        apellido,
        cedula,
        celular="",
        direccion="",
        estado_civil="",
        genero="",
        acepta_terminos=True,
    ):
        self.nombre = nombre.strip()
        self.apellido = apellido.strip()
        self.cedula = cedula.strip()
        self.celular = celular.strip()
        self.direccion = direccion.strip()
        self.estado_civil = estado_civil.strip()
        self.genero = genero.strip()
        self.acepta_terminos = acepta_terminos

    def validar(self):
        errores = []
        if not self.nombre:
            errores.append(("nombre", "Ingrese los nombres."))
        if not self.apellido:
            errores.append(("apellido", "Ingrese los apellidos."))
        if len(self.cedula) != 10 or not self.cedula.isdigit():
            errores.append(("cedula", "La cédula debe tener 10 dígitos."))
        if (
            len(self.celular) != 10
            or not self.celular.isdigit()
            or not self.celular.startswith("09")
        ):
            errores.append(
                ("celular", "El celular debe tener 10 dígitos y empezar con 09.")
            )
        if not self.direccion:
            errores.append(("direccion", "Ingrese la dirección."))
        if self.estado_civil not in ESTADOS_CIVILES:
            errores.append(("estado_civil", "Seleccione el estado civil."))
        if self.genero not in ("Masculino", "Femenino"):
            errores.append(("genero", "Seleccione el género."))
        if not self.acepta_terminos:
            errores.append(("terminos", "Debe aceptar los términos y condiciones."))
        return errores

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    def como_lista(self):
        return [
            self.nombre,
            self.apellido,
            self.cedula,
            self.celular,
            self.direccion,
            self.estado_civil,
            self.genero,
        ]


class RegistroEstudiantes:
    def __init__(self, archivo):
        self.archivo = Path(archivo)
        self.estudiantes = []
        self.cargar()

    def existe(self, cedula):
        return any(e.cedula == cedula for e in self.estudiantes)

    def agregar(self, estudiante):
        if self.existe(estudiante.cedula):
            raise ValueError(f"Ya existe un registro con la cédula {estudiante.cedula}.")
        self.estudiantes.append(estudiante)
        self.guardar_archivo()

    def eliminar(self, indice):
        if indice < 0 or indice >= len(self.estudiantes):
            raise IndexError("El estudiante seleccionado ya no existe.")
        eliminado = self.estudiantes.pop(indice)
        self.guardar_archivo()
        return eliminado

    def cargar(self):
        if not self.archivo.exists():
            return
        with self.archivo.open("r", newline="", encoding="utf-8") as archivo:
            for numero_linea, fila in enumerate(csv.reader(archivo), start=1):
                if not fila:
                    continue
                if len(fila) != 8:
                    raise ValueError(
                        f"Registro inválido en {self.archivo.name}, línea {numero_linea}."
                    )
                nombre, apellido, cedula, celular, direccion, estado, genero, terminos = fila
                if self.existe(cedula):
                    raise ValueError(
                        f"Cédula duplicada en {self.archivo.name}, línea {numero_linea}."
                    )
                self.estudiantes.append(
                    Estudiante(
                        nombre,
                        apellido,
                        cedula,
                        celular,
                        direccion,
                        estado,
                        genero,
                        terminos == "1",
                    )
                )

    def guardar_archivo(self):
        self.archivo.parent.mkdir(parents=True, exist_ok=True)
        with self.archivo.open("w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            for estudiante in self.estudiantes:
                escritor.writerow(
                    [
                        *estudiante.como_lista(),
                        "1" if estudiante.acepta_terminos else "0",
                    ]
                )
