#!/usr/bin/env python3
"""Pos-processamento nao destrutivo da campanha CE02."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


BASE = Path(__file__).resolve().parents[3]


def sha256(caminho):
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def ler_texto(caminho):
    if not caminho.exists():
        return ""
    return caminho.read_text(
        encoding="utf-8", errors="replace"
    )


def fase_atingida(texto):
    if "Starting Bounded Model Checking" in texto:
        return "BMC_INICIADO"
    if "Generating GOTO Program" in texto:
        return "GERACAO_GOTO"
    if "Converting" in texto:
        return "CONVERSAO"
    if "Parsing " in texto:
        return "PARSING"
    return "NAO_IDENTIFICADA"


def classificar(dados, stderr, time_log):
    original = dados.get("resultado_ferramenta")
    codigo = dados.get("codigo_saida")
    watchdog = dados.get("watchdog_acionado", False)

    if watchdog:
        return "TIMEOUT_WATCHDOG", "watchdog_acionado=true"

    if codigo == 124:
        return "TIMEOUT", "GNU timeout: codigo 124"

    if codigo == 137 and original == "TIMEOUT_SIGKILL_PROVAVEL":
        return (
            "TIMEOUT_SIGKILL_PROVAVEL",
            "Codigo 137; timeout provavel, nao confirmado"
        )

    if codigo == 139 and "signal 11" in time_log:
        return (
            "FALHA_INTERNA_SIGSEGV",
            "GNU time: signal 11 (SIGSEGV)"
        )

    if codigo == 134 and "signal 6" in time_log:
        return (
            "FALHA_INTERNA_SIGABRT",
            "GNU time: signal 6 (SIGABRT)"
        )

    if (
        codigo == 254
        and "Cannot unpack non-tuple type" in stderr
    ):
        return (
            "ERRO_CONVERSAO",
            "Erro explicito de conversao do frontend"
        )

    return (
        original or "INDETERMINADO",
        "Classificacao original preservada"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--campanha", required=True)
    args = parser.parse_args()

    origem = (
        BASE / "resultados/esbmc/automatico_v2"
        / args.campanha
    )

    manifesto_path = origem / "manifesto.json"

    if not manifesto_path.is_file():
        parser.error("Manifesto da campanha nao encontrado.")

    manifesto = json.loads(
        manifesto_path.read_text(encoding="utf-8")
    )

    if manifesto.get("campanha") != args.campanha:
        parser.error("Identificador da campanha inconsistente.")

    if manifesto.get("status") != "CONCLUIDA":
        parser.error("Campanha original nao concluida.")

    destino = (
        BASE / "resultados/esbmc/analises"
        / (args.campanha + "_POS")
    )

    # Impede sobrescrita acidental de uma analise anterior.
    destino.mkdir(parents=True, exist_ok=False)

    registros = []
    fontes = []

    for arquivo in sorted(origem.glob("*.json")):
        if arquivo.name == "manifesto.json":
            continue

        dados = json.loads(
            arquivo.read_text(encoding="utf-8")
        )

        caminhos = {
            "json": arquivo,
        }

        for tipo in ("stdout", "stderr", "time"):
            valor = dados.get(f"{tipo}_log")
            if valor:
                caminho = Path(valor)
                if not caminho.is_absolute():
                    caminho = BASE / caminho
                caminhos[tipo] = caminho

        stderr = ler_texto(
            caminhos.get("stderr", Path("/dev/null"))
        )
        time_log = ler_texto(
            caminhos.get("time", Path("/dev/null"))
        )

        revisada, evidencia = classificar(
            dados, stderr, time_log
        )

        registros.append({
            "arquivo": dados.get("arquivo"),
            "sha256_programa": dados.get("sha256"),
            "codigo_saida": dados.get("codigo_saida"),
            "tempo_segundos": dados.get(
                "tempo_controlador_segundos"
            ),
            "classificacao_original": dados.get(
                "resultado_ferramenta"
            ),
            "classificacao_revisada": revisada,
            "fase_atingida": fase_atingida(stderr),
            "evidencia_classificacao": evidencia,
            "defeito_detectado": None,
        })

        for tipo, caminho in caminhos.items():
            fontes.append({
                "tipo": tipo,
                "caminho": str(caminho.relative_to(BASE)),
                "sha256": (
                    sha256(caminho)
                    if caminho.is_file() else None
                ),
            })

    fontes.append({
        "tipo": "manifesto",
        "caminho": str(manifesto_path.relative_to(BASE)),
        "sha256": sha256(manifesto_path),
    })

    if len(registros) != 40:
        raise RuntimeError(
            f"Esperados 40 registros; encontrados {len(registros)}"
        )

    nomes = [r["arquivo"] for r in registros]
    if len(set(nomes)) != 40:
        raise RuntimeError("Arquivos duplicados na campanha.")

    contagem = Counter(
        r["classificacao_revisada"] for r in registros
    )

    relatorio = {
        "protocolo": "CE02_POS_PROCESSAMENTO_V1",
        "campanha_origem": args.campanha,
        "gerado_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "total": len(registros),
        "classificacoes": dict(sorted(contagem.items())),
        "observacao": (
            "Classificacoes derivadas dos logs. "
            "Nao representam deteccao automatica de defeitos."
        ),
        "registros": registros,
        "integridade_fontes": fontes,
    }

    saida_json = destino / "relatorio_revisado.json"
    saida_json.write_text(
        json.dumps(
            relatorio, indent=2, ensure_ascii=False
        ) + "\n",
        encoding="utf-8",
    )

    saida_csv = destino / "classificacao_revisada.csv"

    with saida_csv.open(
        "w", newline="", encoding="utf-8"
    ) as f:
        escritor = csv.DictWriter(
            f, fieldnames=list(registros[0].keys())
        )
        escritor.writeheader()
        escritor.writerows(registros)

    print("CAMPANHA:", args.campanha)
    print("TOTAL:", len(registros))
    print("\nCLASSIFICACAO REVISADA:")

    for nome, quantidade in sorted(contagem.items()):
        print(f"{nome}: {quantidade}")

    print("\nFASES ATINGIDAS:")
    fases = Counter(
        r["fase_atingida"] for r in registros
    )

    for nome, quantidade in sorted(fases.items()):
        print(f"{nome}: {quantidade}")

    print("\nALTERACOES DE CLASSIFICACAO:")
    for registro in registros:
        if (
            registro["classificacao_original"]
            != registro["classificacao_revisada"]
        ):
            print(
                registro["arquivo"],
                registro["classificacao_original"],
                "=>",
                registro["classificacao_revisada"],
            )

    print("\nRESULTADOS EM:", destino)


if __name__ == "__main__":
    main()
