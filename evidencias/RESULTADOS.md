# Fênix · Relatório de recuperação

**Resultado observado em Linux.** A catraca fictícia teria permitido uma entrada indevida ao usar a cópia A. A comparação com o registro atualizado impediu a decisão. Nenhum sistema real foi acessado pelo experimento.

## Ambiente e método

A execução começou em 1 de janeiro de 2027 às 00h16min56s UTC, conforme o [registro do console](linux.txt). Os horários no CSV são fictícios. O laboratório usou uma máquina temporária no VirtualBox, com kernel Linux 6.12.117, Bash 5.2.37 e utilitários da mídia Debian 13.8. A imagem mínima rodou em memória, sem disco persistente, sem adaptador de rede e apenas com a interface local. Os scripts rodaram com UID 65534.

Para cada rodada, o Bash mediu o tempo real da extração e da validação do manifesto. A comparação com a referência e a simulação da catraca ficaram fora do cronômetro. Cada valor é uma única medição em memória. A diferença de 1 ms não permite concluir que uma estratégia é mais rápida.

## Resultados observados

| Rodada | Eventos recuperados | Último ID | Integridade | Diferenças em relação ao CSV atualizado | Tempo medido |
| --- | --- | --- | --- | --- | --- |
| A | 3 | 003 | Confere | Falta a revogação 004 | 27 ms |
| B | 4 | 004 | Confere | Nenhuma | 28 ms |

| Rodada | Decisão do CSV | Decisão da referência | Controle de recuperação | Decisão final |
| --- | --- | --- | --- | --- |
| A | Permitir | Negar | Bloqueia a cópia divergente | Negar |
| B | Negar | Negar | Aceita a cópia atualizada | Negar |

A linha que faltava na restauração A aparece no diff com o sinal de adição porque a referência foi o segundo arquivo comparado.

```diff
+004,10:05,F-07,REVOGADO
```

**Validação.** O [teste automatizado](../testes/verificar.sh) repetiu o cenário e aprovou as 11 verificações, incluindo ausência de autorização, referência ausente e divergência do manifesto. O registro termina com `TOTAL_OK=11` e `FENIX_END rc=0`.

## Conclusão

O SHA-256 confirmou que cada CSV restaurado correspondia à versão registrada no próprio backup. Somente a comparação com uma referência atualizada e preservada revelou que a cópia A omitia a revogação, fazendo a catraca aceitar um crachá que deveria recusar.

**Limite do experimento.** A referência foi preservada de propósito para representar o estado esperado. Se ela também estiver desatualizada, o experimento não detectará o evento ausente. O teste não comprova uma falha na plataforma da seletiva.

[Plano de testes](../testes/PLANO.md) · [Voltar ao projeto](../README.md)
