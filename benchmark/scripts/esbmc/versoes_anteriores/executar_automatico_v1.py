#!/usr/bin/env python3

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


def agora():
    return datetime.now(timezone.utc).isoformat()


def sha256(arquivo):
    h = hashlib.sha256()

    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)

    return h.hexdigest()


def executar(arquivo, conjunto, timeout):
    inicio = datetime.now(timezone.utc)
    identificador = inicio.strftime("%Y%m%dT%H%M%S%fZ")

    pasta = (
        BASE / "resultados" / "esbmc"
        / "automatico" / conjunto
    )
    pasta.mkdir(parents=True, exist_ok=True)

    prefixo = f"{arquivo.stem}__{identificador}"

    stdout_path = pasta / f"{prefixo}.stdout.log"
    stderr_path = pasta / f"{prefixo}.stderr.log"
    json_path = pasta / f"{prefixo}.json"

    comando = [
        ESBMC,
        str(arquivo),
        "--python",
        PYTHON,
        "--z3",
        "--quiet",
    ]

    print(f"\n[{agora()}] Iniciando: {arquivo.name}", flush=True)
    print("Comando:", shlex.join(comando), flush=True)

    inicio_tempo = time.perf_counter()
    timeout_ocorrido = False
    erro_execucao = None
    codigo_saida = None

    with stdout_path.open("wb") as stdout_file, \
         stderr_path.open("wb") as stderr_file:

        processo = None

        try:
            processo = subprocess.Popen(
                comando,
                cwd=str(BASE),
                stdout=stdout_file,
                stderr=stderr_file,
                start_new_session=True,
            )

            try:
                codigo_saida = processo.wait(timeout=timeout)

            except subprocess.TimeoutExpired:
                timeout_ocorrido = True

                # Encerra o grupo de processos.
                try:
                    os.killpg(processo.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass

                try:
                    processo.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(processo.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    processo.wait()

                # Codigo convencional para timeout.
                codigo_saida = 124

        except OSError as erro:
            erro_execucao = str(erro)

    tempo_total = time.perf_counter() - inicio_tempo

    stdout = stdout_path.read_text(
        encoding="utf-8", errors="replace"
    )
    stderr = stderr_path.read_text(
        encoding="utf-8", errors="replace"
    )

    combinado = stdout + "\n" + stderr

    vcc = re.search(
        r"Generated\s+(\d+)\s+VCC\(s\),\s+"
        r"(\d+)\s+remaining after simplification",
        combinado,
    )

    if timeout_ocorrido:
        resultado = "TIMEOUT"
    elif erro_execucao is not None:
        resultado = "ERRO_EXECUCAO"
    elif codigo_saida is not None and codigo_saida < 0:
        resultado = "TERMINADO_POR_SINAL"
    elif "VERIFICATION FAILED" in combinado:
        resultado = "VERIFICATION_FAILED"
    elif "VERIFICATION SUCCESSFUL" in combinado:
        resultado = "VERIFICATION_SUCCESSFUL"
    else:
        resultado = "INDETERMINADO"

    registro = {
        "experimento": "ESBMC_AUTOMATICO",
        "conjunto": conjunto,
        "arquivo": str(arquivo.relative_to(BASE)),
        "sha256": sha256(arquivo),
        "inicio_utc": inicio.isoformat(),
        "fim_utc": agora(),
        "comando": comando,
        "comando_texto": shlex.join(comando),
        "timeout_segundos": timeout,
        "tempo_total_segundos": round(tempo_total, 6),
        "codigo_saida": codigo_saida,
        "timeout_ocorrido": timeout_ocorrido,
        "erro_execucao": erro_execucao,
        "resultado_ferramenta": resultado,
        "vcc_geradas": int(vcc.group(1)) if vcc else None,
        "vcc_restantes": int(vcc.group(2)) if vcc else None,
        "defeito_detectado": None,
        "classificacao_revisada": False,
        "stdout_log": str(stdout_path.relative_to(BASE)),
        "stderr_log": str(stderr_path.relative_to(BASE)),
        "intervalo_antes_segundos": None,
        "execucao_automatizada": True,
    }

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(registro, f, indent=4, ensure_ascii=False)

    print(f"Resultado: {resultado}", flush=True)
    print(f"Codigo de saida: {codigo_saida}", flush=True)
    print(f"Tempo: {tempo_total:.3f}s", flush=True)
    print(f"VCCs geradas: {registro['vcc_geradas']}", flush=True)
    print(f"VCCs restantes: {registro['vcc_restantes']}", flush=True)
    print(f"JSON: {json_path}", flush=True)

    return registro, json_path


def atualizar_intervalo(json_path, intervalo):
    registro = json.loads(
        json_path.read_text(encoding="utf-8")
    )

    registro["intervalo_antes_segundos"] = intervalo

    json_path.write_text(
        json.dumps(registro, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(
        description="Executor automatico de benchmarks ESBMC"
    )

    parser.add_argument(
        "--conjunto",
        choices=["originais", "lote_inicial"],
        required=True,
    )

    grupo = parser.add_mutually_exclusive_group(required=True)

    grupo.add_argument(
        "--id",
        help="Identificador do programa: 01, 02, ..., 40",
    )

    grupo.add_argument(
        "--todos",
        action="store_true",
        help="Executa todos os programas sequencialmente",
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
    )

    parser.add_argument(
        "--intervalo-min",
        type=float,
        default=15.0,
    )

    parser.add_argument(
        "--intervalo-max",
        type=float,
        default=30.0,
    )

    args = parser.parse_args()

    if args.timeout <= 0:
        parser.error("Timeout deve ser maior que zero.")

    if args.intervalo_min < 0:
        parser.error("Intervalo minimo nao pode ser negativo.")

    if args.intervalo_max < args.intervalo_min:
        parser.error(
            "Intervalo maximo deve ser >= intervalo minimo."
        )

    pasta = BASE / args.conjunto

    if args.todos:
        arquivos = sorted(pasta.glob("[0-9][0-9]_*.py"))

        if len(arquivos) != 40:
            parser.error(
                f"Esperados 40 programas; encontrados {len(arquivos)}."
            )

        ids = [arquivo.name[:2] for arquivo in arquivos]

        if ids != [f"{i:02d}" for i in range(1, 41)]:
            parser.error(
                "IDs devem ser unicos e sequenciais de 01 a 40."
            )

    else:
        if not args.id.isdigit():
            parser.error("--id deve ser numerico.")

        identificador = f"{int(args.id):02d}"

        arquivos = sorted(
            pasta.glob(f"{identificador}_*.py")
        )

        if len(arquivos) != 1:
            parser.error(
                f"Esperado um arquivo para ID {identificador}; "
                f"encontrados {len(arquivos)}."
            )

    print("=" * 60)
    print("EXECUTOR EXPERIMENTAL ESBMC")
    print("=" * 60)
    print(f"Conjunto: {args.conjunto}")
    print(f"Programas selecionados: {len(arquivos)}")
    print(f"Timeout por programa: {args.timeout}s")
    print(
        f"Intervalo entre programas: "
        f"{args.intervalo_min} a {args.intervalo_max}s"
    )
    print("Execucao automatizada: SIM")
    print("=" * 60, flush=True)

    resumo = []
    intervalo_anterior = None

    try:
        for indice, arquivo in enumerate(arquivos, start=1):
            print(
                f"\nPROGRAMA {indice}/{len(arquivos)}",
                flush=True,
            )

            registro, json_path = executar(
                arquivo,
                args.conjunto,
                args.timeout,
            )

            atualizar_intervalo(json_path, intervalo_anterior)

            resumo.append({
                "arquivo": arquivo.name,
                "resultado": registro["resultado_ferramenta"],
                "tempo": registro["tempo_total_segundos"],
                "json": str(json_path.relative_to(BASE)),
            })

            # Nao espera apos o ultimo programa.
            if indice < len(arquivos):
                intervalo_anterior = random.uniform(
                    args.intervalo_min,
                    args.intervalo_max,
                )

                print(
                    f"\nAguardando {intervalo_anterior:.2f}s "
                    "antes do proximo programa...",
                    flush=True,
                )

                time.sleep(intervalo_anterior)

    except KeyboardInterrupt:
        print("\nExecucao interrompida pelo usuario.")
        raise SystemExit(130)

    print("\n" + "=" * 60)
    print("RESUMO DAS EXECUCOES")
    print("=" * 60)

    for item in resumo:
        print(
            f"{item['arquivo']}: "
            f"{item['resultado']} "
            f"({item['tempo']:.3f}s)"
        )

    print(f"\nTotal executado: {len(resumo)}")


if __name__ == "__main__":
    main()
