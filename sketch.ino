/*Proyecto utilizando C++, para la generacion de datos de dos sensores y su envio mediante HTTP a una pagina web.

Para visualizar los datos:

1. Entrar en https://roxper.pythonanywhere.com
2. Dar click en el icono de "Run" (boton verde, redondo.)

Tanto el sensor DS18B20 como el de vibracion pueden cambiar
sus falores al mover el potencionetro o en caso de
dar click al sensor.

*/

#include <Wire.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <time.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Adafruit_SSD1306.h>

struct Mediciones {
  float tempC;
  float vibracion;
  boolean sensor_valido;
};

constexpr int ONE_WIRE_BUS = 4; // GPIO donde conectas DATA
constexpr int POT_PIN = 34; // ADC1_CH6 (simula vibracion)

const char* URL = "https://roxper.pythonanywhere.com/lecturas";  // URL del host
constexpr unsigned long INTERVALO_ENVIO = 5000;  // ms

OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensor(&oneWire);
Adafruit_SSD1306 display = Adafruit_SSD1306(128, 48, &Wire);

WiFiClientSecure cliente;
HTTPClient http;
unsigned long ultimoEnvio = 0;

void conectarWiFi() {
  WiFi.begin("Wokwi-GUEST", "", 6);
  Serial.print("Conectando a WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
    Serial.print(".");
  }
  Serial.println(" listo");
}

void enviar(const Mediciones& m) {
  struct tm t;
  if (!getLocalTime(&t)) return;

  char fecha[11], hora[9], json[256];
  strftime(fecha, sizeof(fecha), "%Y-%m-%d", &t);
  strftime(hora, sizeof(hora), "%H:%M:%S", &t);

  int n = snprintf(json, sizeof(json), "[");
  if (m.sensor_valido) {
    n += snprintf(json + n, sizeof(json) - n,
      "{\"fecha\":\"%s\",\"hora\":\"%s\",\"sensor\":\"temperature\",\"medicion\":%.2f},",
      fecha, hora, m.tempC);
  }
  snprintf(json + n, sizeof(json) - n,
    "{\"fecha\":\"%s\",\"hora\":\"%s\",\"sensor\":\"vibration\",\"medicion\":%.2f}]",
    fecha, hora, m.vibracion);

  http.begin(cliente, URL);
  http.addHeader("Content-Type", "application/json");

  int codigo = http.POST(json);
  //201: todo bien. El servidor recibió y aceptó la lectura.
  //-1: el ESP32 no logró conectarse con el servidor.
  //-2: falló el envío de las cabeceras, normalmente porque la conexión se cerró.

  if (codigo == 201) {
    Serial.printf("%s -> Envio y recepcion correcto. \n", json, codigo);
  } else if (codigo == -1) {
    Serial.printf("No se pudieron enviar los datos.");
  } else if (codigo == -2) {
    Serial.println("Fallo al enviar las cabeceras.");
  } else {
    Serial.printf("Error al enviar %s: codigo %d\n", sensor, codigo);
  }
  
  http.end();
  cliente.stop();
}

Mediciones leer_sensores(){
  sensor.requestTemperatures();

  Mediciones m;
  m.tempC = sensor.getTempCByIndex(0);
  m.sensor_valido = (m.tempC != DEVICE_DISCONNECTED_C);
  m.vibracion = (analogRead(POT_PIN) / 4095.0f) * 2.8f;
  return(m);
}

void mostrar_mediciones(const Mediciones& m){
  display.clearDisplay();
  display.setCursor(0, 0);

  if (m.sensor_valido) {
      display.printf("Temp: %.2f C\n", m.tempC);
      Serial.printf("Temperatura: %.2f C\n", m.tempC);
    } else {
      display.println("Error: Sensor de temp sin lectura.");
      display.display();
      Serial.println("Error: Sensonr DS18B20 desconectado o sin lectura");
    } 
    display.printf("Vib: %.2f mm/s RMS\n", m.vibracion);
    display.display();
    Serial.printf("Vibracion: %.2f mm/s RMS\n", m.vibracion);
}

void setup() {
  Serial.begin(115200);
  sensor.begin();
  Wire.begin(21, 22); // SDA, SCL
  analogReadResolution(12); // 0 a 4095

 if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    for (;;); // Detener si no responde la pantalla
  }

  display.clearDisplay();
  display.setTextColor(WHITE);
  display.setTextSize(1);
  display.display();
  
  http.setReuse(false);
  conectarWiFi();
  configTime(-6 * 3600, 0, "pool.ntp.org");  // Ciudad de México
  cliente.setInsecure();  // no valida el certificado; solo para pruebas
}

void loop() {
  Mediciones m = leer_sensores();
  mostrar_mediciones(m);
  if (millis() - ultimoEnvio >= INTERVALO_ENVIO) {
    ultimoEnvio = millis();
    if (WiFi.status() != WL_CONNECTED) conectarWiFi();
    enviar(m);
  }
  
  delay(1000);

}