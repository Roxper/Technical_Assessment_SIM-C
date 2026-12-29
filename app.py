from pathlib import Path

from flask import Flask, jsonify, render_template_string, request


from lectores import crear_lectura
from modelos import Sensor, EvaluadorRango
from monitor import Historico, Monitor

monitor = Monitor(
    sensores=[Sensor("temperature", 20, 50), Sensor("vibration", 0.1, 1.4)],
    lectores=[],
    historico=Historico(Path(__file__).with_name("historico.jsonl")),
    evaluador=EvaluadorRango(),
)

app = Flask(__name__)

PAGINA_ENTRADA = """<!doctype html>
<meta charset="utf-8">
<h1>Technical Assessment - IoT</h1>
<h2>Connected industrial device</h2>
<table cellpadding="8" style="text-align:left">
<thead><tr><th>SENSOR</th><th>READ</th><th>DAY</th><th>HOUR</th><th>STATE</th></tr></thead>
<tbody id="filas"></tbody>
</table>
<p><button onclick="location.href='/historial'">Event history</button></p>
<div id="estado" style="width:600px;max-width:100%;padding:40px 0;text-align:center;font-weight:bold"></div>
<button id="revisar" hidden style="margin-top:16px;padding:10px 20px">Checking the sistem</button>
<div id="aviso" hidden style="width:600px;max-width:100%;margin-top:12px;padding:20px 0;
border:2px solid #555;text-align:center"></div>

<script>
const $ = id => document.getElementById(id);
let marcaActual = "";   
let marcaRevision = null;
let cerrando = false;

$("revisar").onclick = () => {
  marcaRevision = marcaActual;
  $("revisar").disabled = true;
  $("aviso").textContent = "Waiting for new readings";
  $("aviso").hidden = false;
};

function ocultar() {
  $("revisar").hidden = true;
  $("revisar").disabled = false;
  $("aviso").hidden = true;
  marcaRevision = null;
  cerrando = false;
}

function pintar(d) {
  $("filas").replaceChildren(...d.filas.map(e => {
    const tr = document.createElement("tr");
    const nombre = e.sensor.charAt(0).toUpperCase() + e.sensor.slice(1);
    for (const v of [nombre, e.medicion, e.fecha, e.hora,
                     e.alerta ? "Out of Range" : "Normal"]) {
      tr.insertCell().textContent = v;
    }
    return tr;
  }));

  const caja = $("estado");
  caja.textContent = d.mensaje;
  caja.style.background = d.color;
  caja.style.color = d.color === "green" ? "white" : "black";

  marcaActual = d.filas.map(e => e.fecha + " " + e.hora).sort().pop() || "";
  if (cerrando) return;

  if (d.mensaje !== "System Normal") {
    $("revisar").hidden = false;
  } else if (marcaRevision === null) {
    ocultar();
  } else if (marcaActual !== marcaRevision) {
    cerrando = true;
    $("aviso").textContent = "System recovered";
    setTimeout(ocultar, 4000);
  }
}

async function actualizar() {
  try {
    const r = await fetch("/estado", {cache: "no-store"});
    if (r.ok) pintar(await r.json());
  } catch (error) {
    console.log("No connection:", error);
  }
  setTimeout(actualizar, 3000);
}
actualizar();
</script>
"""

PAGINA_HISTORIAL = """<!doctype html>
<meta charset="utf-8">
<title>Historial de eventos</title>
<h1>Historial de eventos</h1>
<p><button onclick="location.href='/'">Regresar</button></p>
<table border="1" cellpadding="8" style="border-collapse:collapse;text-align:left">
<tr><th>DATE</th><th>HOUR</th><th>SENSOR</th><th>READ</th><th>STATE</th></tr>
{% for e in eventos %}
<tr><td>{{ e.fecha }}</td><td>{{ e.hora }}</td><td>{{ e.sensor|capitalize }}</td>
<td>{{ e.medicion }}</td><td>{{ e.alerta or "Normal" }}</td></tr>
{% else %}
<tr><td colspan="5">Without event history.</td></tr>
{% endfor %}
</table>
"""
@app.get("/historial")
def historial():
    return render_template_string(PAGINA_HISTORIAL, eventos=monitor.historico.eventos[::-1])

@app.post("/lecturas")
def recibir():
    try:
        datos = request.get_json(force=True)
        for d in datos if isinstance(datos, list) else [datos]:
            monitor.procesar(crear_lectura(d))
    except (KeyError, TypeError, ValueError) as error:
        return jsonify(error=str(error)), 400
    return jsonify(ok=True), 201

@app.get("/estado")
def estado():
    ultimas = {e["sensor"]: e for e in monitor.historico.eventos}
    filas = [ultimas[n] for n in ("temperatura", "vibracion") if n in ultimas]
    alertados = [e["sensor"] for e in filas if e["alerta"]]
    if len(alertados) >= 2:
        mensaje, color = "System unstable, Please check immediately.", "red"
    elif alertados:
        mensaje, color = f"{alertados[0]} sensor out of range. Please check.", "gold"
    else:
        mensaje, color = "System Normal", "green"
    return jsonify(filas=filas, mensaje=mensaje, color=color)


@app.get("/")
def inicio():
    return PAGINA_ENTRADA


if __name__ == "__main__":
    app.run(port=8000)