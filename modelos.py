#* Se importa para evitar escribir codigo innecesario
from dataclasses import dataclass

#*@dataclass -> Genera metodos esenciales 
#* __init__() - Constructor para inicializar atributos
#* __repr__() - Representacion en texto al imprimir el obj
#* __eq__() - Capacidad de comparar los datos de 2 objs usando ==
#* (frozen=True) - Hace que los datos no se puedan modificar después de crear el objeto (inmutables)
@dataclass(frozen=True)
#? Lectura - Declara los datos por obtener de los archivos
class Lectura:
    fecha: str
    hora: str
    sensor: str
    medicion: float

#? Sensor 
@dataclass(frozen=True)
class Sensor:
    nombre: str    
    val_minimo: float
    val_maximo: float

@dataclass(frozen=True)
class Alerta:
    sensor: Sensor
    lectura: Lectura
    estado: str 
    
    def __str__(self):
        s = self.sensor
        return(f"{s.nombre.capitalize()} {self.estado}: {self.lectura.medicion}"
               f"(rango {s.val_minimo}-{s.val_maximo})")
    
class EvaluadorRango:
    def evaluar(self, sensor, lectura):        
        if lectura.medicion < sensor.val_minimo:
            return Alerta(sensor, lectura, "under of range.")
        if lectura.medicion > sensor.val_maximo:
            return Alerta(sensor, lectura, "over of range.")
        else:
            return None
