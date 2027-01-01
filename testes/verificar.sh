#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
source ./fenix.sh
amostra=$(mktemp -d /tmp/fenix-teste.XXXXXXXX)
readonly amostra
trap 'rm -rf -- "$amostra"' EXIT
n=0
conferir() {
    if [[ $1 != "$2" ]]; then
        printf 'FALHA | %s | esperado %s | obtido %s\n' "$3" "$2" "$1" >&2
        exit 1
    fi
    ((n+=1))
    printf 'OK %02d | %s\n' "$n" "$3"
}

saida=$(bash ./fenix.sh)
conferir "$(grep -c '^eventos.csv: OK$' <<< "$saida")" 2 'dois manifestos conferem'
conferir "$(grep '^eventos=' <<< "$saida")" $'eventos=3 ultimo_id=003\neventos=4 ultimo_id=004' 'contagem sem cabecalho e ultimo ID'
conferir "$(grep '^diff_rc=' <<< "$saida")" $'diff_rc=1\ndiff_rc=0' 'somente A diverge da referencia'
conferir "$(grep -E '^[+-][0-9]' <<< "$saida")" '+004,10:05,F-07,REVOGADO' 'unica diferenca e a revogacao'
conferir "$(grep '^copia=A ' <<< "$saida")" 'copia=A sem_controle=PERMITIR referencia=NEGAR controle=BLOQUEAR_DIVERGENCIA com_controle=NEGAR' 'A bloqueada apesar do hash valido'
conferir "$(grep '^copia=B ' <<< "$saida")" 'copia=B sem_controle=NEGAR referencia=NEGAR controle=ACEITAR_COPIA com_controle=NEGAR' 'B aceita e cracha negado'
conferir "$(grep '^permissoes_' <<< "$saida")" 'permissoes_indevidas_sem_controle=1 com_controle=0' 'efeito do controle'
conferir "$(grep -Ec '^tempo_real_s=[0-9]+[.][0-9]+$' <<< "$saida")" 2 'tempo nas duas rodadas'

# Controles negativos usam uma amostra separada das duas restaurações.
printf 'id,hora,cracha,evento\n' > "$amostra/eventos.csv"
(cd "$amostra" && sha256sum eventos.csv > manifesto.sha256)
conferir "$(decisao "$amostra/eventos.csv")" NEGAR 'nenhuma autorizacao por padrao'
conferir "$(controle "$amostra" "$amostra/ausente.csv")" BLOQUEAR_SEM_REFERENCIA 'referencia ausente'
printf '001,09:45,F-07,EMITIDO\n' >> "$amostra/eventos.csv"
cp "$amostra/eventos.csv" "$amostra/atual.csv"
conferir "$(controle "$amostra" "$amostra/atual.csv")" BLOQUEAR_INTEGRIDADE 'manifesto divergente mesmo com referencia igual'
printf 'TOTAL_OK=%d\n' "$n"
