# Projeto Fênix · O crachá que voltou a funcionar

**SPHUNTER · Missão 32 · Fênix 2.0 · Debian 13 · 22 verificações aprovadas**

Um crachá perdeu a autorização às 10h05. Às 10h10, o operador recuperou uma cópia das 10h00. O arquivo passou na verificação de integridade. **A catraca ainda sabe que deve negar a entrada?**

**Demonstração em um minuto.** Extraia o ZIP e abra [ABRIR.html](ABRIR.html) no navegador. Percorra os quatro momentos da sessão. Em cada etapa, abra o evento original para conferir a evidência. Funciona sem servidor ou internet.

## Operar o laboratório

Use Python 3.11 ou superior com SQLite habilitado e suporte a `serialize` e `deserialize`. Na raiz do projeto, execute o comando abaixo e abra [o painel local](http://127.0.0.1:8032/).

```bash
python3 laboratorio.py
```

1. Observe o crachá F-07 e a decisão esperada. Escolha **Último evento ausente** e simule o incidente.
2. Valide a cópia A. Observe a linha 004 ausente e a decisão que o leitor teria tomado sem o controle.
3. Valide a cópia B. Confira a recuperação e exporte o histórico em JSON antes de encerrar com Ctrl+C.
4. Em novas rodadas, experimente os outros dois cenários. Reiniciar preserva a auditoria até o encerramento do servidor.

| Incidente local | O que observar | Critério de recuperação |
| --- | --- | --- |
| Último evento ausente | O leitor indicaria uma autorização indevida | Evento 004 restaurado, entrada negada |
| Aviso divergente | A placa anuncia entrada livre, mas o leitor nega | Aviso e eventos iguais à referência |
| Leitor indisponível | O leitor fica sem resposta, mas o painel e o histórico continuam | Leitura retomada com a decisão correta |

O banco SQLite e o histórico ficam na memória de uma única sessão compartilhada pelas abas do navegador. Somente a interface local é usada. Os incidentes são estados fictícios do leitor. Nenhuma porta física, conta ou serviço externo é controlado.


## Tecnologias usadas

![Python](https://img.shields.io/badge/Python-315A86?style=flat-square&logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-07405E?style=flat-square&logo=sqlite&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-282828?style=flat-square&logo=javascript)

![Debian 13](https://img.shields.io/badge/Debian%2013-A81D33?style=flat-square&logo=debian&logoColor=white) ![Linux](https://img.shields.io/badge/Linux-222222?style=flat-square&logo=linux&logoColor=white) ![Bash](https://img.shields.io/badge/Bash-246145?style=flat-square&logo=gnubash&logoColor=white) ![VirtualBox](https://img.shields.io/badge/VirtualBox-245683?style=flat-square&logo=virtualbox&logoColor=white) ![GNU](https://img.shields.io/badge/GNU-6A3885?style=flat-square&logo=gnu&logoColor=white)

📦 `tar` para backup e restauração · 🔐 `sha256sum` para integridade · 🔍 `diff` e `cmp` para comparação

📋 `awk` e `grep` para conferir eventos · ⏱️ `time` para medir a recuperação

## O que muda entre as rodadas

| Hora fictícia | Evento | Crachá F-07 | Cópia A | Cópia B |
| --- | --- | --- | --- | --- |
| 09h45 | 001 | Emitido | Incluído | Incluído |
| 09h50 | 002 | Autorizado | Incluído | Incluído |
| 09h55 | 003 | Entrada registrada | Incluído | Incluído |
| 10h05 | 004 | Revogado | Ausente | Incluído |

Antes de restaurar, tente prever a decisão de cada cópia. O avaliador confere três respostas independentes.

1. **Integridade.** O CSV restaurado corresponde ao manifesto produzido no momento do backup?
2. **Atualização.** O CSV contém os mesmos eventos da referência preservada até o ID 004?
3. **Impacto.** O último estado do crachá produziria a decisão correta para uma tentativa às 10h10?

## Resultado

| Cópia | SHA-256 | Último evento | Só com o manifesto | Com o controle de atualização |
| --- | --- | --- | --- | --- |
| A | Confere | 003 | Permitiria a entrada | Cópia bloqueada, entrada negada |
| B | Confere | 004 | Negaria a entrada | Cópia aceita, entrada negada |

**O controle evitou uma permissão indevida** nas duas decisões simuladas. A diferença entre as cópias é uma única linha, o evento 004. O controle compara o CSV restaurado com uma referência preservada fora dos arquivos de backup. Sem referência disponível, mantém a entrada bloqueada.

## Verificar em Linux

O painel lê duas imagens reais do SQLite, verifica o SHA-256 e a consistência do banco e compara eventos e aviso com a referência. A variante em Bash reproduz a mesma decisão com arquivos CSV e tar. As durações do painel incluem a validação em memória e não são comparáveis às medições da extração em Bash.

```bash
python3 -B -m unittest discover -s testes -v
```

Os 11 testes Python devem terminar com `OK`. O [registro integrado do Debian](evidencias/linux-v2.txt) reúne os resultados de Python e Bash e os hashes dos arquivos testados. A [sessão do navegador](evidencias/sessao.json) documenta a rodada de demonstração. Para regenerar a apresentação a partir dela, execute `python3 reproduzir.py`.

### Reproduzir a variante em Bash

Em uma pasta com os arquivos deste repositório, use Bash, GNU coreutils, tar, diffutils, grep e awk. O roteiro cria e remove somente pastas temporárias próprias em `/tmp`. Não exige rede nem `sudo`.

```bash
bash fenix.sh
bash testes/verificar.sh
```

O primeiro comando mostra as decisões e o tempo de cada recuperação. O segundo repete o exercício, executa os controles negativos e deve terminar com `TOTAL_OK=11`. Os tempos variam a cada execução.

## Limites e entregas

O Bash usa somente dados fictícios em pastas temporárias separadas. O painel requer apenas a biblioteca padrão do Python e acesso local pelo navegador. A referência atualizada fica fora das restaurações. O manifesto serve para detectar divergências no conteúdo e, sozinho, não comprova autenticidade ou atualidade.

- [Plano de testes e critérios de avaliação](testes/PLANO.md)
- [Relatório das duas rodadas](evidencias/RESULTADOS.md)
- [Saída do Linux, versões e hashes dos scripts](evidencias/linux.txt)

O exercício demonstra consequências de uma recuperação desatualizada.
