"""Fênix: simulação em memória, isolada de serviços e identidades reais."""
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter_ns

BASE = Path(__file__).resolve().parent
EVENTOS = [
    ("001", "09:45", "EMITIDO"),
    ("002", "09:50", "AUTORIZADO"),
    ("003", "09:55", "ENTRADA"),
    ("004", "10:05", "REVOGADO"),
]
CENARIOS = {"perda": "Último evento ausente", "aviso": "Aviso divergente",
            "pausa": "Leitor indisponível"}
AVISO = "Acesso restrito"
ARQUIVOS = {"/": ("index.html", "text/html"), "/painel.js": ("painel.js", "text/javascript"),
            "/estilo.css": ("estilo.css", "text/css"), "/portico.svg": ("portico.svg", "image/svg+xml")}


def resumo(dados):
    return hashlib.sha256(dados).hexdigest()


def ler(db):
    return (db.execute("SELECT * FROM eventos ORDER BY id").fetchall(),
            db.execute("SELECT texto FROM aviso").fetchone()[0])


def decisao(eventos):
    estado = "Negar"
    for _, _, evento in eventos:
        if evento in ("AUTORIZADO", "REVOGADO"):
            estado = "Permitir" if evento == "AUTORIZADO" else "Negar"
    return estado


class Laboratorio:
    def __init__(self):
        self.log = []
        self.rodada = 0
        self.reiniciar()

    def reiniciar(self):
        self.rodada += 1
        self.fase, self.cenario, self.ultimo = "inicial", None, None
        self.referencia = (list(EVENTOS), AVISO)
        self.copias, self.manifestos = {}, {}
        banco = sqlite3.connect(":memory:", isolation_level=None)
        try:
            banco.executescript("""
                CREATE TABLE eventos(id TEXT PRIMARY KEY, hora TEXT, evento TEXT);
                CREATE TABLE aviso(texto TEXT);
            """)
            banco.execute("INSERT INTO aviso VALUES (?)", (AVISO,))
            for nome, linhas in (("A", EVENTOS[:3]), ("B", EVENTOS[3:])):
                banco.executemany("INSERT INTO eventos VALUES (?,?,?)", linhas)
                self.copias[nome] = banco.serialize()
                self.manifestos[nome] = resumo(self.copias[nome])
            self.ativo = ler(banco)
        finally:
            banco.close()
        self.registrar("Cópias A e B criadas")

    def registrar(self, acao):
        linhas, aviso = self.ativo
        self.log.append(dict(numero=len(self.log)+1, rodada=self.rodada,
            utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            acao=acao, fase=self.fase, cenario=self.cenario, eventos=len(linhas),
            aviso=aviso, leitura=self.leitura(), teste=self.ultimo))

    def leitura(self):
        if self.fase == "incidente" and self.cenario == "pausa":
            return "Sem resposta"
        return decisao(self.ativo[0])

    def simular(self, cenario):
        if cenario not in CENARIOS or self.fase != "inicial":
            raise ValueError
        self.cenario, self.fase = cenario, "incidente"
        # Só a representação do leitor muda. Os dois backups são imutáveis.
        if cenario == "perda":
            self.ativo = (EVENTOS[:3], AVISO)
        if cenario == "aviso":
            self.ativo = (list(EVENTOS), "Entrada livre")
        self.registrar(CENARIOS[cenario])

    def restaurar(self, nome):
        if self.fase != "incidente" or nome not in self.copias:
            raise ValueError
        inicio = perf_counter_ns()
        dados = self.copias[nome]
        integro = resumo(dados) == self.manifestos[nome]
        atual = False
        candidato = None
        if integro:
            db = sqlite3.connect(":memory:")
            try:
                db.deserialize(dados)
                if db.execute("PRAGMA quick_check").fetchone() == ("ok",):
                    candidato = ler(db)
                    atual = candidato == self.referencia
            except sqlite3.DatabaseError:
                candidato = None
            finally:
                db.close()
        if atual:
            self.ativo = candidato
            self.fase = "recuperado"
        duracao = perf_counter_ns() - inicio
        self.ultimo = dict(copia=nome, sha256=integro, atual=atual,
                           duracao_us=round(duracao/1000, 1),
                           decisao=decisao(candidato[0]) if candidato else None,
                           registros=len(candidato[0]) if candidato else None)
        self.registrar("Cópia " + nome + (" aplicada" if atual else " bloqueada"))

    def estado(self):
        return dict(rodada=self.rodada, versao=len(self.log), fase=self.fase,
                    cenario=self.cenario, eventos=self.ativo[0], aviso=self.ativo[1],
                    leitura=self.leitura(), esperado=decisao(self.referencia[0]),
                    controle="Validado" if self.ativo == self.referencia and
                    self.leitura() != "Sem resposta" else "Bloqueado",
                    ultimo=self.ultimo, auditoria=self.log[-12:][::-1])

    def exportar(self):
        return dict(escopo="Simulação local F-07", versao=2, sqlite=sqlite3.sqlite_version,
                    sha256_copias=self.manifestos, referencia=self.referencia,
                    estado=self.estado(), historico=self.log)

    def executar(self, acao):
        if acao == "reiniciar":
            self.reiniciar()
        elif acao in CENARIOS:
            self.simular(acao)
        else:
            self.restaurar(acao)


class Painel(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def resposta(self, dados, tipo="application/json", codigo=200):
        if not isinstance(dados, bytes):
            dados = json.dumps(dados, ensure_ascii=False, indent=2).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo+"; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        if self.path == "/evidencias.json":
            self.send_header("Content-Disposition", 'attachment; filename="fenix.json"')
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.headers.get("Host") != self.server.local:
            return self.resposta({}, codigo=403)
        if self.path in ARQUIVOS:
            arquivo, tipo = ARQUIVOS[self.path]
            return self.resposta((BASE / "painel" / arquivo).read_bytes(), tipo)
        if self.path == "/estado":
            return self.resposta(self.server.lab.estado())
        if self.path == "/evidencias.json":
            return self.resposta(self.server.lab.exportar())
        self.resposta({}, codigo=404)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.local or
                self.headers.get("Origin") != "http://"+self.server.local or
                self.headers.get("X-Fenix") != "2"):
            return self.resposta({}, codigo=403)
        if self.headers.get("If-Match") != str(len(self.server.lab.log)):
            return self.resposta({}, codigo=409)
        try:
            if not self.path.startswith("/acao/"):
                raise ValueError
            self.server.lab.executar(self.path[6:])
        except ValueError:
            return self.resposta({}, codigo=400)
        self.resposta(self.server.lab.estado())


def servidor(porta=8032):
    httpd = HTTPServer(("127.0.0.1", porta), Painel)
    httpd.local = "127.0.0.1:" + str(httpd.server_port)
    httpd.lab = Laboratorio()
    return httpd


if __name__ == "__main__":
    if sys.version_info < (3, 11) or not hasattr(sqlite3.Connection, "serialize"):
        sys.exit("Use Python 3.11 ou superior com suporte a SQLite serialize/deserialize.")
    with servidor() as httpd:
        print("Fênix em http://" + httpd.local + " • Ctrl+C encerra o laboratório.", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
