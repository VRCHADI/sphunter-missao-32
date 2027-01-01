import json
import unittest
import threading
from http.client import HTTPConnection
from laboratorio import Laboratorio, servidor


class Recuperacao(unittest.TestCase):
    def setUp(self):
        self.lab = Laboratorio()

    def test_base(self):
        self.assertEqual(self.lab.leitura(), "Negar")
        self.assertEqual(len(self.lab.ativo[0]), 4)

    def test_copia_antiga_integra(self):
        self.lab.simular("perda")
        self.assertEqual(self.lab.leitura(), "Permitir")
        self.assertEqual(self.lab.estado()["controle"], "Bloqueado")
        self.lab.restaurar("A")
        self.assertTrue(self.lab.ultimo["sha256"])
        self.assertFalse(self.lab.ultimo["atual"])
        self.assertEqual(self.lab.fase, "incidente")

    def test_aviso_sem_perda(self):
        self.lab.simular("aviso")
        self.assertEqual(self.lab.ativo[1], "Entrada livre")
        self.assertEqual(self.lab.leitura(), "Negar")
        self.assertEqual(self.lab.estado()["controle"], "Bloqueado")

    def test_indisponibilidade_local(self):
        self.lab.simular("pausa")
        self.assertEqual(self.lab.leitura(), "Sem resposta")
        self.assertEqual(self.lab.estado()["controle"], "Bloqueado")

    def test_recuperacao_completa(self):
        for caso in ["perda","aviso","pausa"]:
            with self.subTest(caso=caso):
                self.lab.reiniciar()
                self.lab.simular(caso)
                antes = self.lab.ativo
                self.lab.restaurar("A")
                self.assertEqual(self.lab.ativo, antes)
                self.lab.restaurar("B")
                self.assertEqual(self.lab.fase, "recuperado")
                self.assertEqual(self.lab.ativo, self.lab.referencia)
                self.assertEqual(self.lab.leitura(), "Negar")
                self.assertGreater(self.lab.ultimo["duracao_us"], 0)

    def test_manifesto_divergente(self):
        self.lab.simular("pausa")
        self.lab.manifestos["B"] = "inválido"
        self.lab.restaurar("B")
        self.assertFalse(self.lab.ultimo["sha256"])
        self.assertEqual(self.lab.leitura(), "Sem resposta")

    def test_transicoes(self):
        for acao in ["A", "B", "outro"]:
            with self.assertRaises(ValueError):
                self.lab.executar(acao)
        self.assertEqual(len(self.lab.log), 1)

    def test_auditoria_entre_rodadas(self):
        self.lab.simular("perda")
        self.lab.restaurar("A")
        self.lab.reiniciar()
        self.assertEqual(self.lab.exportar()["historico"][2]["teste"]["copia"], "A")
        self.assertEqual(self.lab.estado()["rodada"], 2)


class Interface(unittest.TestCase):
    def setUp(self):
        self.httpd = servidor(0)
        self.addCleanup(self.httpd.server_close)
        threading.Thread(target=self.httpd.serve_forever, args=(0.01,), daemon=True).start()
        self.addCleanup(self.httpd.shutdown)
        self.origem = "http://" + self.httpd.local

    def enviar(self, caminho, codigo, metodo="GET", **h):
        c = HTTPConnection(self.httpd.local, timeout=3)
        try:
            c.request(metodo, caminho, headers=h)
            resp = c.getresponse()
            self.assertEqual(resp.status, codigo)
            return resp.read()
        finally:
            c.close()

    def test_arquivos_painel(self):
        for arq in ["/","/estilo.css","/painel.js","/portico.svg"]:
            self.assertGreater(len(self.enviar(arq, 200)), 100)
        self.enviar("/laboratorio.py", 404)

    def test_sessao(self):
        for i,acao in enumerate(("perda","A","B"),1):
            self.enviar("/acao/"+acao, 200,"POST",Origin=self.origem,
                        **{"If-Match":str(i),"X-Fenix":"2"})
        rel = json.loads(self.enviar("/evidencias.json",200))
        self.assertEqual(len(rel["historico"]),4)
        self.assertEqual(rel["estado"]["fase"],"recuperado")

    def test_controle_de_origem_e_versao(self):
        self.enviar("/acao/pausa",403,"POST")
        self.enviar("/acao/pausa",409,"POST",Origin=self.origem,**{"X-Fenix":"2","If-Match":"0"})
        self.assertEqual(json.loads(self.enviar("/estado",200))["versao"],1)
