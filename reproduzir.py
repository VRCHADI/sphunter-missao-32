"""Gera um relato portátil da primeira rodada registrada em sessao.json."""
import json
from pathlib import Path

base = Path(__file__).resolve().parent
registro = json.loads((base / "evidencias/sessao.json").read_text(encoding="utf-8-sig"))
passos = [e for e in registro["historico"] if e["rodada"] == 1]
if [e["fase"] for e in passos] != ["inicial", "incidente", "incidente", "recuperado"]:
    raise ValueError("A reprodução exige a sessão de referência do projeto.")
pagina = """<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fênix • Evidência interativa</title>
<style>
*{box-sizing:border-box}body{background:#10151c;color:#eef2f4;font:16px/1.55 system-ui;margin:0;padding:5vh 5vw}
main{max-width:950px;margin:auto}header,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:10px}
header,small,footer{font:600 13px/1.5 monospace;letter-spacing:.07em;color:#ffab73}
h1{font-size:clamp(2rem,5vw,3.5rem);letter-spacing:-.055em;line-height:1.1;margin:.55em 0}
article{display:grid;grid-template-columns:44% 1fr;align-items:center;background:radial-gradient(ellipse at 14% 40%,#2c434b,#16202b 60%);padding:4%;gap:4%;border:1px solid #344553;border-radius:22px}
svg{width:100%}h2{margin:0;line-height:1.25;font-size:26px}p{color:#c3cdd6}b{color:#71dec5}
nav{margin:26px 0}button{font:inherit;cursor:pointer;padding:12px 16px;color:inherit;background:#1c2631;border:1px solid #384450;border-radius:10px;flex:1}
button[aria-pressed=true],#proximo{background:#ff9e61;color:#1c1511;border-color:#ff9e61;font-weight:bold}
footer{color:#a5bacc}#proximo{flex:none;font-size:14px}
details{margin:20px 0;color:#b0bfce;font:14px/1.6 monospace}pre{white-space:pre-wrap;overflow-wrap:anywhere}
summary{cursor:pointer}
@media(max-width:680px){article{display:block;padding:20px}svg{display:block;max-width:215px;margin:auto}nav{display:grid;grid-template-columns:1fr 1fr}button{padding:9px 6px}footer{font-size:11px}}
</style>
<main>
<header><span>FÊNIX / M32</span><span>REPRODUÇÃO LOCAL</span></header>
<h1>Um crachá voltou do passado.</h1>
<p>O crachá F-07 foi revogado às 10h05. Cinco minutos depois, qual backup você usaria para decidir se a porta deve abrir?</p>
<nav aria-label="Etapas da sessão"><button>01 · Início</button><button>02 · Perda</button><button>03 · Cópia A</button><button>04 · Cópia B</button></nav>
<article>__PORTICO__<section aria-live="polite"><small id="id"></small><h2 id="titulo"></h2><p id="descricao"></p><b id="resposta"></b><p id="validacao"></p></section></article>
<details><summary>Conferir evento original em JSON</summary><pre id="json"></pre></details>
<footer><span>SESSÃO SIMULADA · F-07<br>Dados registrados no painel local</span><button id="proximo">Avançar →</button></footer>
</main>
<script>
const trilha=__DADOS__;
const textos=[
"O leitor conhece os quatro eventos. A última decisão registrada revoga o acesso. A resposta esperada é negar.",
"O leitor perdeu o evento 004 e voltou a indicar que o crachá tem autorização. O controle mantém a passagem bloqueada.",
"A cópia A preservou exatamente os três eventos que existiam às 10h00. Seu hash confere. Mesmo assim, ela restauraria uma autorização que já perdeu a validade.",
"A cópia B inclui a revogação e confere com a referência. O leitor voltou a negar a entrada. Integridade e atualização respondem a perguntas diferentes."
];
const botoes=[...document.querySelectorAll("nav button")];
const ver=id=>document.getElementById(id);
let atual=0;
function mostrar(i){
 atual=i;const p=trilha[i],t=p.teste;
 botoes.forEach((b,j)=>b.setAttribute("aria-pressed",String(i===j)));
 ver("id").textContent="EVENTO "+p.numero+" / 4  ·  "+p.eventos+" REGISTROS";
 ver("titulo").textContent=p.acao;
 ver("descricao").textContent=textos[i];
 ver("resposta").textContent="Resposta do leitor  ·  "+p.leitura;
 ver("validacao").textContent=t?"SHA-256 "+(t.sha256?"válido":"inválido")+"  ·  "+(t.atual?"Atualizada":"Desatualizada")+"  ·  "+t.duracao_us.toLocaleString("pt-BR")+" µs":"Aviso  ·  "+p.aviso;
 ver("json").textContent=JSON.stringify(p,null,2);
 ver("proximo").textContent=i===3?"Rever ↻":"Avançar →";
}
botoes.forEach((b,i)=>b.onclick=()=>mostrar(i));
ver("proximo").onclick=()=>mostrar((atual+1)%4);
mostrar(0);
</script></html>"""
pagina = pagina.replace("__PORTICO__", (base / "painel/portico.svg").read_text(encoding="utf-8"))
pagina = pagina.replace("__DADOS__", json.dumps(passos, ensure_ascii=False).replace("<", r"\u003c"))
(base / "ABRIR.html").write_bytes(pagina.encode())
