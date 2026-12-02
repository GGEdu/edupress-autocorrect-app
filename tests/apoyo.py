"""Utilidades comunes de las pruebas: rutas y un servidor falso compatible con OpenAI."""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "corrector"))

CORRECCION = {
    "nota": 6, "nota_maxima": 10, "comentario_alumno": "Bien encaminado.", "alertas": [],
    "criterios": [
        {"criterio": "Funciona", "puntos": 4, "maximo": 5, "evidencia": "return $n;", "justificacion": "Falla con 1."},
        {"criterio": "Estilo", "puntos": 2, "maximo": 5, "evidencia": "", "justificacion": "Nombres poco claros."},
    ],
}


def respuesta_chat(texto: str, modelo: str = "falso/modelo") -> dict:
    return {
        "model": modelo,
        "choices": [{"message": {"role": "assistant", "content": texto}}],
        "usage": {"prompt_tokens": 1200, "completion_tokens": 300},
    }


class ServidorFalso:
    """Responde con la lista de (código, cuerpo, cabeceras) que se le da, en orden, y guarda las peticiones."""

    def __init__(self, respuestas):
        self.respuestas = list(respuestas)
        self.peticiones = []
        falso = self

        class Manejador(BaseHTTPRequestHandler):
            def do_POST(self):
                largo = int(self.headers.get("Content-Length", 0))
                falso.peticiones.append({
                    "ruta": self.path,
                    "autorizacion": self.headers.get("Authorization"),
                    "cuerpo": json.loads(self.rfile.read(largo)),
                })
                codigo, cuerpo, cabeceras = falso.respuestas.pop(0)
                datos = cuerpo.encode() if isinstance(cuerpo, str) else json.dumps(cuerpo).encode()
                self.send_response(codigo)
                for k, v in (cabeceras or {}).items():
                    self.send_header(k, v)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(datos)))
                self.end_headers()
                self.wfile.write(datos)

            def log_message(self, *args):
                pass

        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        self.url = f"http://127.0.0.1:{self.servidor.server_address[1]}/v1"

    def __enter__(self):
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *args):
        self.servidor.shutdown()
        self.servidor.server_close()
