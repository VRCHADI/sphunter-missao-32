# Projeto Fênix · O crachá que voltou a funcionar

**SPHUNTER · Missão 32 · Laboratório local concluído em Debian 13 · 11 de 11 verificações aprovadas**

Um crachá perdeu a autorização às 10h05. Às 10h10, o operador recuperou uma cópia das 10h00. O arquivo passou na verificação de integridade. **A catraca ainda sabe que deve negar a entrada?**

O experimento compara duas restaurações do mesmo registro de eventos. A catraca é fictícia. Sua única saída é uma palavra no terminal. Não há conexão com portas, contas, equipamentos ou serviços reais.

## Tecnologias usadas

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

Antes de restaurar, o operador anota sua previsão para cada cópia. O avaliador confere três respostas independentes.

1. **Integridade.** O CSV restaurado corresponde ao manifesto produzido no momento do backup?
2. **Atualização.** O CSV contém os mesmos eventos da referência preservada até o ID 004?
3. **Impacto.** O último estado do crachá produziria a decisão correta para uma tentativa às 10h10?

## Resultado

| Cópia | SHA-256 | Último evento | Só com o manifesto | Com o controle de atualização |
| --- | --- | --- | --- | --- |
| A | Confere | 003 | Permitiria a entrada | Cópia bloqueada, entrada negada |
| B | Confere | 004 | Negaria a entrada | Cópia aceita, entrada negada |

**Uma permissão indevida caiu para zero** nas duas decisões simuladas. A diferença entre as cópias é uma única linha, o evento 004. O controle compara o CSV restaurado com uma referência preservada fora dos arquivos de backup. Sem referência disponível, mantém a entrada bloqueada.

## Reproduzir em Linux

Em uma pasta com os arquivos deste repositório, use Bash, GNU coreutils, tar, diffutils, grep e awk. O roteiro cria e remove somente pastas temporárias próprias em `/tmp`. Não exige rede nem `sudo`.

```bash
bash fenix.sh
bash testes/verificar.sh
```

O primeiro comando mostra as decisões e o tempo de cada recuperação. O segundo repete o exercício, executa os controles negativos e deve terminar com `TOTAL_OK=11`. Os tempos variam a cada execução.

## Limites e entregas

Somente dados fictícios, em pastas temporárias separadas no Linux, sem rede, instalações ou privilégios administrativos. A referência atualizada fica fora das restaurações. O manifesto serve para detectar divergências no conteúdo e, sozinho, não comprova autenticidade ou atualidade.

- [Plano de testes e critérios de avaliação](testes/PLANO.md)
- [Relatório das duas rodadas](evidencias/RESULTADOS.md)
- [Saída do Linux, versões e hashes dos scripts](evidencias/linux.txt)

O exercício demonstra consequências de uma recuperação desatualizada.
