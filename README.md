Technical Assessment - Smart Industrial Monitoring & Control (IoT)
- Una planta de manufactura necesita monitorear y controlar un dispositivo industrial conectado.

Arquitectura de la solución 
- El proyecto sigue un diseño orientado a objetos (POO) separado por responsabilidades, con nombres internos en español y salidas en la pagina web en inglés:
- firmware/sketch.ino: Codigo utilizado en Wokwi para leer los datos de los sensores, muestra los valores en un display simulado y en el monitor serial, asi como tambien los envía cada 5s a la pagina web.
- src/modelos.py: Define las clases (Lectura, Sensor, Alerta) y EvaluadorRango.
- src/monitor.py: Define a Monitor, encargado del procesamiento de las lecturas y a Historico, quien las almacena.
- src/lectores.py	Construye lecturas a partir de diccionarios; lectores de archivos CSV y JSON
- src/app.py: Aplicación web en Flask que despliega el panel principal.
  - En el panel principal se encuentra
    - Una tabla con los datos más recientes:
      SENSOR	    READ	  DATE	      HOUR	  STATE
      Temperature	 x    aaaa-mm-dd	hh:mm:ss	Normal o Out of Range
      Vibration	   x    aaaa-mm-dd	hh:mm:ss	Normal o Out of Range
    - Un botón "Event history" que despliega una tabla con todo el historial de eventos registrados.
    - Un panel que indica el Estado de los sensores mediante mensajes y colores.
      - Color verde, si el sistema esta normal
      - Color amarillo, si uno de los sensores tiene datos fuera de rango.
      - Color rojo, si ambos sensores estan fuera de rango.
    - Un boton "Checking the sistem", el cual solo aparece si se detecta que el sistema no esta normal y simula una instrucción de solicitar que el personal revise el sistema, no se desactiva hasta que el sistema registre una nueva lectura normal en ambos sensores.

Tecnologías utilizadas
- Para el desarrollo se utilizó:
  - Python 3.13 (dataclasses, abc, pathlib, csv, json).
  - Flask para la interfaz web y el endpoint API.
  - HTML / JavaScript mínimo embebido en app.py para el uso de botones y visualización.
  - Comunicación mediante HTTPS 
  - Wokwi como simulador para la tarjeta ESP32, el display ssd1306, el sensor de temperatura ds18b20 y un potenciometro simulando el sensor de vibración.
  - Librerías de Arduino para el funcionamento de la simulación (OneWire, DallasTemperature, Adafruit SSD1306, Adafruit GFX).
- Para el despliegue se utilizó:
  - Git/GitHub como repositorio en línea.
  - PythonAnywhere como host web.

Instrucciones de instalación

- Entrar a PythonAnywhere y registrarse.
- Presionar la pestaña "Consoles", seguido de "New Console Bash"
- En la consola:
  - Clonar el repositorio
  - Crear un entorno virtual con python 3.13
  - Instalar el contenido de requirements.txt
- En la pestaña Web:
  - Elegir Add a new web app
    - Seleccionar Manual configuration
    - Seleccionar la version de Python 3.13.
  - En la sección Virtualenv:
    - Escribir el nombre del entorno virtual creado.
  - En la sección Code:
    - Abrir el WSGI configuration file.
    - Borrar su contenido.
    - Agregar las lineas de codigo:
      import sys
      ruta = "/home/USUARIO_PA/NOMBRE_DEL_ENTORNO_VIRTUAL/src"
      if ruta not in sys.path:
        sys.path.insert(0, ruta)
      from app import app as application
  - En la sección Reload:
    - Pulsar el botón Reload.
   
- En Wokwi:
  - Agregar al host en la linea const char* URL = ...

Instrucciones de ejecución
- Entrar en el link https://roxper.pythonanywhere.com
- Entrar en el link https://wokwi.com/projects/484709642967118849
- Iniciar la simulación.
- Esperar al envio y recepción de datos.

Pruebas realizadas
- Se probó la enviando datos de los sensores dentro de rango.
- Se probó la enviando datos de los sensores fuera de rango.
- Se probó con la simualción de Wokwi detenida.
- Se probó refrescando la pagina web https://roxper.pythonanywhere.com y consultando el historial de eventos.

Limitaciones conocidas
- Sin configuración externa de umbrales en el sensor de temperatura, el parámetro minimo por defecto es de 20 °C y el parametro maximo por defecto es 50 °C.
- Sin configuración externa de umbrales en el sensor de vibración, el parámetro minimo por defecto es de 0.1 mm/s RMS y el parametro maximo por defecto es 1.4 mm/s RMS.
- Solo pueden modificarse desde scr/app.py
- No es posible descargar directamente el historial de eventos.

Herramientas de IA utilizadas y su uso:
- Se utilizaron las IA's Claude y Gemini
  - Se utilizaron principalmente en la resolución de dudas en con respecto a conceptos.
  - En la generación de app.py y toda la implementación de FLASK en el proyecto.
  - En la implementación de la comunicación via HTTP entre Wokwi y PythonAnywhere
  - Determinar el uso de JSON Lines para conservar el historial de eventos.
