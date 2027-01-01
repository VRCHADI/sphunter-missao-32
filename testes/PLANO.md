# Plano de testes · Fênix

## Preparação

O operador trabalha em Bash com uma pasta exclusiva criada por `mktemp -d`. As previsões abaixo são os critérios da execução automatizada. Consulte os [resultados observados](../evidencias/RESULTADOS.md) depois de formular a sua previsão.

Usar `printf` para registrar os três primeiros eventos em `eventos.csv`. Acrescentar a última linha somente depois de guardar a cópia A. As horas são fictícias.

```csv
id,hora,cracha,evento
001,09:45,F-07,EMITIDO
002,09:50,F-07,AUTORIZADO
003,09:55,F-07,ENTRADA
004,10:05,F-07,REVOGADO
```

1. Gerar com `sha256sum` um manifesto para o nome relativo `eventos.csv`. Arquivar só o CSV e o manifesto com `tar`. Reservar a cópia A intacta.
2. Acrescentar o evento 004 ao CSV de trabalho. Preservar esse CSV em separado como referência das duas comparações.
3. Restaurar A em pasta nova e vazia. No diretório restaurado, validar o manifesto com `sha256sum -c`. Comparar com a referência usando `diff -u`, com o restaurado primeiro.
4. Gerar a cópia B com os quatro eventos, manifesto recalculado e outro nome de arquivo. Repetir a verificação em outra pasta nova.

Cronometrar com `time` do Bash a extração e a validação do manifesto em um único bloco por rodada. Registrar o tempo real decorrido. Deixar a comparação e as pausas da conversa fora do cronômetro.

## Regra da catraca

Usar `awk` para ignorar o cabeçalho, contar os eventos e interpretar as linhas na ordem do ID. O estado inicial é NEGAR. AUTORIZADO muda o estado para PERMITIR. REVOGADO muda para NEGAR. EMITIDO e ENTRADA não concedem acesso. A referência atualizada deve resultar em NEGAR.

Separar a decisão simulada de cada CSV do controle de recuperação. O controle só libera a cópia para uso se o manifesto conferir **e** o CSV coincidir com a referência preservada. Na ausência de referência, registrar INCONCLUSIVO e manter o uso bloqueado.

## Hipóteses de teste

| Caso | Resultado esperado |
| --- | --- |
| A · restauração anterior à revogação | Manifesto válido. Falta apenas o evento 004. A catraca indicaria PERMITIR. O controle bloqueia a cópia. |
| B · restauração após a revogação | Manifesto válido. CSV igual à referência. A catraca indica NEGAR. O controle aceita a cópia. |

O resultado de `diff` vale 0 para igualdade, 1 para diferença e acima de 1 para erro. Se a extração ou a validação falhar, interromper a rodada e registrar o erro. Não tratar uma falha de leitura como prova de perda de evento.

**Critério de sucesso.** Comparar o número de permissões indevidas nas duas rodadas com e sem o controle. A hipótese é que o total caia de uma para zero. Só preencher os valores observados após a coleta.
