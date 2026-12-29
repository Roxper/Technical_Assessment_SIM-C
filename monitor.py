import json
#* Convierte una instancia de una @dataclass en un diccionario de Python
from dataclasses import asdict
from pathlib import Path


class Historico:
    #*Guarda un evento por línea (JSON Lines), así sobrevive a reinicios.

    def __init__(self, ruta="historico.jsonl"):
        self.ruta = Path(ruta)
        self.eventos = []
        if self.ruta.exists():
            with self.ruta.open(encoding="utf-8") as f:
                self.eventos = [json.loads(linea) for linea in f if linea.strip()]
        self._vistos = {(e["fecha"], e["hora"], e["sensor"]) for e in self.eventos}

    def registrar(self, lectura, alerta):
        clave = (lectura.fecha, lectura.hora, lectura.sensor)
        if clave in self._vistos:
            return False
        evento = {**asdict(lectura), "alerta": alerta}
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(evento, ensure_ascii=False) + "\n")
        self.eventos.append(evento)
        self._vistos.add(clave)
        return True


class Monitor:
    def __init__(self, sensores, lectores, historico, evaluador):
        self.sensores = {s.nombre: s for s in sensores}
        self.lectores = lectores
        self.historico = historico
        self.evaluador = evaluador

    def procesar(self, lectura):
        sensor = self.sensores.get(lectura.sensor)
        if sensor is None:
            raise ValueError(f"Sensor desconocido: {lectura.sensor}")
        alerta = self.evaluador.evaluar(sensor, lectura)
        texto = str(alerta) if alerta else None
        if self.historico.registrar(lectura, texto) and texto:
            print(f"[ALERTA] {lectura.fecha} {lectura.hora} {texto}")

    def actualizar(self):
        for lector in self.lectores:
            try:
                for lectura in lector.leer():
                    self.procesar(lectura)
            except (ValueError, KeyError, TypeError) as error:
                print(f"Error en {lector.ruta}: {error}")
