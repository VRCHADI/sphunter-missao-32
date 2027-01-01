"use strict";
const el = id => document.getElementById(id);
const cenarios = [
  ["perda","01","Último evento ausente","O leitor esquece a revogação das 10h05."],
  ["aviso","02","Aviso divergente","O texto do portão contradiz a decisão do leitor."],
  ["pausa","03","Leitor indisponível","A leitura para, mas a auditoria continua."]
];
const copias = [
  ["A","A","Backup das 10h00","3 eventos · anterior à revogação"],
  ["B","B","Backup das 10h06","4 eventos · posterior à revogação"]
];
const motivos = {
  perda:"Faltou a revogação. O controle impede a liberação indevida.",
  aviso:"O aviso diz “Entrada livre”, embora o crachá esteja revogado.",
  pausa:"O leitor está em pausa. O portão permanece fechado."
};
const eventos = [["09:45","Emissão"],["09:50","Autorização"],["09:55","Entrada"],["10:05","Revogação"]];
let estado, escolha, ocupado = false;
function texto(tag, valor) {
  const item = document.createElement(tag);
  item.textContent = valor;
  return item;
}
function selecionar(id) {
  escolha = id;
  for (const botao of el("opcoes").children)
    botao.setAttribute("aria-pressed", String(botao.value === id));
  el("acao").textContent = estado.fase === "inicial" ? "Simular incidente  →" :
    estado.fase === "incidente" ? "Validar e restaurar " + id + "  →" : "Nova rodada  ↻";
}
function renderizar(s) {
  estado = s;
  document.body.dataset.fase = s.fase;
  const inicio = s.fase === "inicial", falha = s.fase === "incidente";
  el("fase").textContent = inicio ? "Estado inicial" : falha ? "Incidente ativo" : "Recuperado";
  el("leitura").textContent = s.leitura;
  el("controle").textContent = s.controle;
  el("aviso").textContent = s.aviso;
  el("motivo").textContent = falha ? motivos[s.cenario] : "O crachá foi revogado às 10h05. A entrada deve ser negada.";
  el("etapa").textContent = inicio ? "Escolha o incidente" : falha ? "Escolha a cópia" : "Recuperação concluída";
  el("instrucao").textContent = inicio ? "Observe o leitor e escolha uma falha para simular. O exercício usa apenas dados fictícios." :
    falha ? "Cada cópia tem seu próprio manifesto. Só uma versão que confere com a referência pode voltar ao uso." :
    "O aviso e os quatro eventos conferem com a referência. O leitor voltou a negar a entrada. Exporte o registro da sessão para guardar a evidência.";
  el("opcoes").replaceChildren();
  for (const [id, nro, titulo, desc] of inicio ? cenarios : falha ? copias : []) {
    const b = document.createElement("button");
    b.value = id;
    b.className = "opcao";
    const caixa = document.createElement("div");
    caixa.append(texto("b", titulo), texto("i", desc));
    b.append(texto("span", nro), caixa);
    b.onclick = () => selecionar(id);
    el("opcoes").append(b);
  }
  const u = s.ultimo;
  el("retorno").textContent = u ? "Cópia " + u.copia + " · SHA-256 " + (u.sha256 ? "válido" : "inválido") +
    " · " + u.duracao_us.toLocaleString("pt-BR") + " µs. " +
    (u.atual ? "Referência confirmada." : u.decisao === "Permitir" ?
      "Bloqueada. A revogação está ausente e o leitor permitiria a entrada." : "Bloqueada. A cópia não foi validada.") : "";
  el("contagem").textContent = s.eventos.length + " / 4";
  el("eventos").replaceChildren();
  eventos.forEach(([hora, nome], i) => {
    const id = String(i+1).padStart(3,"0");
    const presente = s.eventos.some(linha => linha[0] === id);
    const tr = document.createElement("tr");
    if (!presente) tr.className = "falta";
    for (const v of [id,hora,nome,presente ? "Presente" : "Ausente"]) tr.append(texto("td", v));
    el("eventos").append(tr);
  });
  el("rodada").textContent = "RODADA " + s.rodada;
  el("historico").replaceChildren();
  for (const item of s.auditoria) {
    const li = document.createElement("li");
    li.append(texto("span","#" + item.numero + " · R" + item.rodada), item.acao);
    el("historico").append(li);
  }
  selecionar(inicio ? "perda" : falha ? (u ? "B" : "A") : "reiniciar");
}
async function agir(acao) {
  if (ocupado) return;
  ocupado = true;
  el("acao").disabled = el("reiniciar").disabled = true;
  try {
    const resposta = acao ? await fetch("/acao/"+acao, {method:"POST", headers:{"X-Fenix":"2","If-Match":String(estado.versao)}}) :
      await fetch("/estado");
    if (resposta.status === 409) {
      renderizar(await (await fetch("/estado")).json());
      el("retorno").textContent = "Outra aba mudou o cenário. Confira o estado atualizado.";
    } else if (!resposta.ok) throw Error();
    else renderizar(await resposta.json());
  } catch {
    el("retorno").textContent = "Não foi possível atualizar. Confira o servidor local e recarregue a página.";
  } finally {
    ocupado = false;
    el("acao").disabled = el("reiniciar").disabled = !estado;
  }
}
el("acao").onclick = () => agir(escolha);
el("reiniciar").onclick = () => agir("reiniciar");
agir();
