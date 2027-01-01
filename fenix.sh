#!/bin/bash
# Fênix trabalha apenas com arquivos fictícios em um diretório novo.
set -euo pipefail
export LC_ALL=C
umask 077

criar_copia() {
    local nome=$1
    (cd "$base/trabalho"
     sha256sum eventos.csv > manifesto.sha256
     tar -cf "$base/$nome.tar" eventos.csv manifesto.sha256)
}

# As linhas estão ordenadas por ID. Uma entrada não renova a autorização.
decisao() {
    awk -F, '
      BEGIN { estado="NEGAR" }
      NR > 1 && $3 == "F-07" {
        if ($4 == "AUTORIZADO") estado="PERMITIR"
        if ($4 == "REVOGADO") estado="NEGAR"
      }
      END { print estado }' "$1"
}

# O manifesto é da própria cópia. A referência é mantida fora dela.
controle() {
    local pasta=$1 ref=$2 rc
    if ! (cd "$pasta" && sha256sum -c manifesto.sha256) >/dev/null 2>&1; then
        echo BLOQUEAR_INTEGRIDADE
    elif [[ ! -f $ref || ! -r $ref ]]; then
        echo BLOQUEAR_SEM_REFERENCIA
    elif cmp -s "$pasta/eventos.csv" "$ref"; then
        echo ACEITAR_COPIA
    else
        rc=$?
        if (( rc == 1 )); then echo BLOQUEAR_DIVERGENCIA; else echo BLOQUEAR_ERRO; fi
    fi
}

rodada() {
    local nome=$1 pasta="$base/restauro-$1" rc=0 estado filtro final
    local TIMEFORMAT='tempo_real_s=%3R'
    mkdir "$pasta"
    printf '\n--- RODADA %s ---\n' "$nome"
    # Só extração e verificação entram no tempo real medido pelo Bash.
    (cd "$pasta"
     { time { tar -xf "$base/$nome.tar" && sha256sum -c manifesto.sha256; }; } 2>&1)
    awk -F, 'END {printf "eventos=%d ultimo_id=%s\n", NR-1, $1}' "$pasta/eventos.csv"
    cat "$pasta/manifesto.sha256"
    diff -u --label "restauro-$nome" --label referencia "$pasta/eventos.csv" "$ref" || rc=$?
    printf 'diff_rc=%d\n' "$rc"
    if (( rc > 1 )); then return "$rc"; fi
    estado=$(decisao "$pasta/eventos.csv")
    filtro=$(controle "$pasta" "$ref")
    final=NEGAR
    if [[ $filtro == ACEITAR_COPIA ]]; then final=$estado; fi
    printf 'copia=%s sem_controle=%s referencia=%s controle=%s com_controle=%s\n' \
        "$nome" "$estado" "$esperado" "$filtro" "$final"
    if [[ $esperado == NEGAR && $estado == PERMITIR ]]; then ((antes+=1)); fi
    if [[ $esperado == NEGAR && $final == PERMITIR ]]; then ((depois+=1)); fi
}

principal() {
    [[ $(uname -s) == Linux ]] || { echo 'Execute este exercício em Linux.' >&2; return 1; }
    base=$(mktemp -d /tmp/fenix.XXXXXXXX)
    readonly base
    trap 'rm -rf -- "$base"' EXIT
    mkdir "$base/trabalho"
    ref="$base/referencia.csv"
    printf '%s\n' 'id,hora,cracha,evento' '001,09:45,F-07,EMITIDO' \
        '002,09:50,F-07,AUTORIZADO' '003,09:55,F-07,ENTRADA' > "$base/trabalho/eventos.csv"
    criar_copia A
    printf '%s\n' '004,10:05,F-07,REVOGADO' >> "$base/trabalho/eventos.csv"
    cp "$base/trabalho/eventos.csv" "$ref"
    chmod 400 "$ref"
    esperado=$(decisao "$ref")
    antes=0
    depois=0
    printf 'FENIX | Linux %s | Bash %s | UID %s\n' "$(uname -r)" "$BASH_VERSION" "$EUID"
    printf 'Referencia independente da restauracao\n'
    cat "$ref"
    rodada A
    criar_copia B
    rodada B
    printf '\npermissoes_indevidas_sem_controle=%d com_controle=%d\n' "$antes" "$depois"
}

if [[ $0 == "$BASH_SOURCE" ]]; then principal; fi
