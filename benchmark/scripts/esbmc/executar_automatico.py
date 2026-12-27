#!/usr/bin/env python3
"""Executor experimental ESBMC v2 — campanha rastreável."""

import argparse
import hashlib
import json
import os
import random
import re
import shlex
import signal
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
ESBMC = "/usr/bin/esbmc"
PYTHON = "/usr/bin/python3"
TIMEOUT = "/usr/bin/timeout"
GNU_TIME = "/usr/bin/time"


def utc():
    return datetime.now(timezone.utc).isoformat()


def hash_arquivo(caminho):
    h = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def salvar_json(caminho, dados):
    caminho.write_text(
        json.dumps(dados, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def extrair_metrica(texto, nome):
    encontrado = re.search(
        rf"^{re.escape(nome)}=(.+)$",
        texto,
        flags=re.MULTILINE,
    )
    return encontrado.group(1).strip() if encontrado else None


def executar(arquivo, pasta, conjunto, limite, tolerancia,
             intervalo_anterior):
    identificador = arquivo.stem
    prefixo = pasta / identificador

    stdout_path = Path(str(prefixo) + ".stdout.log")
    stderr_path = Path(str(prefixo) + ".stderr.log")
    tempo_path = Path(str(prefixo) + ".time.log")
    json_path = Path(str(prefixo) + ".json")

    comando_esbmc = [
        ESBMC, str(arquivo.resolve()),
        "--python", PYTHON, "--z3", "--quiet",
    ]

    comando = [
        GNU_TIME,
        "-f",
        "TEMPO_REAL=%e\nTEMPO_USUARIO=%U\n"
        "TEMPO_SISTEMA=%S\nMEMORIA_MAX_KB=%M",
        "-o", str(tempo_path.resolve()),
        TIMEOUT,
        "--signal=TERM",
        f"--kill-after={tolerancia}s",
        f"{limite}s",
        *comando_esbmc,
    ]

    inicio_utc = utc()
    inicio = time.monotonic()
    codigo = None
    erro = None
    watchdog = False

    print(f"\n[{inicio_utc}] {arquivo.name}", flush=True)
    print(shlex.join(comando), flush=True)

    with stdout_path.open("wb") as stdout, \
         stderr_path.open("wb") as stderr:

        processo = None

        try:
            processo = subprocess.Popen(
                comando,
                cwd=BASE,
                stdout=stdout,
                stderr=stderr,
                start_new_session=True,
            )

            try:
                # Proteção adicional contra travamento do controlador.
                codigo = processo.wait(
                    timeout=limite + tolerancia + 30
                )

            except subprocess.TimeoutExpired:
                watchdog = True

                try:
                    os.killpg(processo.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

                codigo = processo.wait()

        except OSError as exc:
            erro = str(exc)

    duracao = time.monotonic() - inicio

    saida = stdout_path.read_text(
        encoding="utf-8", errors="replace"
    )
    erros = stderr_path.read_text(
        encoding="utf-8", errors="replace"
    )

    metricas = (
        tempo_path.read_text(
            encoding="utf-8", errors="replace"
        )
        if tempo_path.exists() else ""
    )

    combinado = saida + "\n" + erros

    vcc = re.search(
        r"Generated\s+(\d+)\s+VCC\(s\),\s+"
        r"(\d+)\s+remaining after simplification",
        combinado,
    )

    # O codigo 137 isoladamente nao comprova timeout:
    # pode haver outro motivo para SIGKILL.
    if watchdog:
        resultado = "TIMEOUT_WATCHDOG"
    elif erro is not None:
        resultado = "ERRO_EXECUCAO"
    elif codigo == 124:
        resultado = "TIMEOUT"
    elif codigo == 137 and duracao >= limite:
        resultado = "TIMEOUT_SIGKILL_PROVAVEL"
    elif codigo is not None and codigo < 0:
        resultado = "TERMINADO_POR_SINAL"
    elif codigo == 137:
        resultado = "TERMINADO_SIGKILL"
    elif "ERROR: Cannot unpack non-tuple type" in combinado:
        resultado = "ERRO_CONVERSAO"
    elif "VERIFICATION FAILED" in combinado:
        resultado = "VERIFICATION_FAILED"
    elif "VERIFICATION SUCCESSFUL" in combinado:
        resultado = "VERIFICATION_SUCCESSFUL"
    elif codigo == 254:
        resultado = "ERRO_FERRAMENTA"
    elif codigo not in (None, 0):
        resultado = "ERRO_OU_RESULTADO_NAO_CLASSIFICADO"
    else:
        resultado = "INDETERMINADO"

    registro = {
        "protocolo": "ESBMC_AUTOMATICO_V2",
        "arquivo": str(arquivo.relative_to(BASE)),
        "conjunto": conjunto,
        "sha256": hash_arquivo(arquivo),
        "inicio_utc": inicio_utc,
        "fim_utc": utc(),
        "comando": comando,
        "comando_texto": shlex.join(comando),
        "comando_esbmc": comando_esbmc,
        "timeout_segundos": limite,
        "tolerancia_sigkill_segundos": tolerancia,
        "intervalo_antes_segundos": intervalo_anterior,
        "tempo_controlador_segundos": round(duracao, 6),
        "tempo_real_gnu": extrair_metrica(
            metricas, "TEMPO_REAL"
        ),
        "tempo_usuario_gnu": extrair_metrica(
            metricas, "TEMPO_USUARIO"
        ),
        "tempo_sistema_gnu": extrair_metrica(
            metricas, "TEMPO_SISTEMA"
        ),
        "memoria_max_kb": extrair_metrica(
            metricas, "MEMORIA_MAX_KB"
        ),
        "codigo_saida": codigo,
        "watchdog_acionado": watchdog,
        "erro_execucao": erro,
        "resultado_ferramenta": resultado,
        "vcc_geradas": int(vcc.group(1)) if vcc else None,
        "vcc_restantes": int(vcc.group(2)) if vcc else None,
        "defeito_detectado": None,
        "classificacao_revisada": False,
        "stdout_log": str(stdout_path.relative_to(BASE)),
        "stderr_log": str(stderr_path.relative_to(BASE)),
        "time_log": str(tempo_path.relative_to(BASE)),
        "execucao_automatizada": True,
    }

    salvar_json(json_path, registro)

    print(
        f"RESULTADO={resultado} | EXIT={codigo} | "
        f"TEMPO={duracao:.3f}s",
        flush=True,
    )

    return registro


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--conjunto",
        choices=["originais", "lote_inicial"],
        required=True,
    )

    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--id")
    grupo.add_argument("--todos", action="store_true")

    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--tolerancia", type=int, default=5)
    parser.add_argument("--intervalo-min", type=float, default=15)
    parser.add_argument("--intervalo-max", type=float, default=30)

    args = parser.parse_args()

    if args.timeout <= 0 or args.tolerancia <= 0:
        parser.error("Timeout e tolerancia devem ser positivos.")

    if args.intervalo_min < 0:
        parser.error("Intervalo minimo invalido.")

    if args.intervalo_max < args.intervalo_min:
        parser.error("Intervalo maximo inferior ao minimo.")

    origem = BASE / args.conjunto

    if args.todos:
        arquivos = sorted(origem.glob("[0-9][0-9]_*.py"))

        ids = [p.name[:2] for p in arquivos]

        if ids != [f"{i:02d}" for i in range(1, 41)]:
            parser.error("Esperados IDs unicos de 01 a 40.")
    else:
        if not args.id.isdigit():
            parser.error("ID deve ser numerico.")

        identificador = f"{int(args.id):02d}"
        arquivos = sorted(
            origem.glob(f"{identificador}_*.py")
        )

        if len(arquivos) != 1:
            parser.error("ID nao corresponde a um arquivo unico.")

    campanha = (
        datetime.now(timezone.utc).strftime(
            "CE02_%Y%m%dT%H%M%S%fZ"
        )
    )

    pasta = (
        BASE / "resultados" / "esbmc"
        / "automatico_v2" / campanha
    )
    pasta.mkdir(parents=True, exist_ok=False)

    manifesto = {
        "campanha": campanha,
        "protocolo": "ESBMC_AUTOMATICO_V2",
        "inicio_utc": utc(),
        "conjunto": args.conjunto,
        "total_planejado": len(arquivos),
        "timeout_segundos": args.timeout,
        "tolerancia_segundos": args.tolerancia,
        "intervalo_min": args.intervalo_min,
        "intervalo_max": args.intervalo_max,
        "execucao_automatizada": True,
        "status": "EM_EXECUCAO",
        "resultados": [],
    }

    manifesto_path = pasta / "manifesto.json"
    salvar_json(manifesto_path, manifesto)

    print(f"CAMPANHA={campanha}", flush=True)
    print(f"PASTA={pasta}", flush=True)

    intervalo_anterior = None

    try:
        for indice, arquivo in enumerate(arquivos):
            if indice > 0:
                espera = random.uniform(
                    args.intervalo_min,
                    args.intervalo_max,
                )

                print(
                    f"Intervalo programado: {espera:.3f}s",
                    flush=True,
                )

                inicio_espera = time.monotonic()
                time.sleep(espera)
                intervalo_anterior = round(
                    time.monotonic() - inicio_espera, 6
                )

            registro = executar(
                arquivo, pasta, args.conjunto,
                args.timeout, args.tolerancia,
                intervalo_anterior,
            )

            manifesto["resultados"].append({
                "arquivo": registro["arquivo"],
                "resultado": registro["resultado_ferramenta"],
                "codigo_saida": registro["codigo_saida"],
                "tempo_segundos":
                    registro["tempo_controlador_segundos"],
            })

            salvar_json(manifesto_path, manifesto)

    except KeyboardInterrupt:
        manifesto["status"] = "INTERROMPIDA"
        raise

    except Exception:
        manifesto["status"] = "ERRO_EXECUTOR"
        raise

    else:
        manifesto["status"] = "CONCLUIDA"

    finally:
        manifesto["fim_utc"] = utc()
        manifesto["total_executado"] = len(
            manifesto["resultados"]
        )
        salvar_json(manifesto_path, manifesto)

        print(
            f"\nSTATUS={manifesto['status']}",
            flush=True,
        )
        print(
            f"TOTAL={manifesto['total_executado']}",
            flush=True,
        )
        print(
            f"MANIFESTO={manifesto_path}",
            flush=True,
        )


if __name__ == "__main__":
    main()
