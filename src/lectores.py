import csv
import json
from abc import ABC, abstractmethod
from pathlib import Path

from modelos import Lectura

#* Definicion de que vamos a leer
#* define las columnas a leer
def crear_lectura(d):
    return Lectura(str(d["fecha"]), str(d["hora"]), str(d["sensor"]).strip().lower(), float(d["medicion"]))


class Lector(ABC):
    def __init__(self, ruta):
        self.ruta = Path(ruta)

    @abstractmethod
    def _filas(self, archivo):
        ...

    def leer(self):
        if not self.ruta.exists():
            return []
        with self.ruta.open(encoding="utf-8", newline="") as archivo:
            return [crear_lectura(f) for f in self._filas(archivo)]


class LectorCSV(Lector):
    def _filas(self, archivo):
        return csv.DictReader(archivo)


class LectorJSON(Lector):
    def _filas(self, archivo):
        return json.load(archivo)
