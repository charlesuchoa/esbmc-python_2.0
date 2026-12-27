#!/usr/bin/env python3
"""CE05-E: 16 pares históricos congelados; execução sequencial ESBMC 8.8.0.

Uso: python3 ce05_e.py --plan-only
     python3 ce05_e.py
Sem dependências pip. Não modifica os modelos nem o repositório Git.
"""
import argparse
import ast
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from collections import Counter
from datetime import datetime, timezone

BASE_COMMIT = "627443ad57a5a8c967d7e0fe84c1926db0179451"
ARCHIVE_SHA = "aa3e6a96adf19ecdd7d1ab79ecde834f65b9207f45450d7936036c10a9372d58"
BINARY_SHA = "ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1"
TIMEOUT = 900
KILL_AFTER = 5
AS_BYTES = 4294967296
UNWIND = 20
PYTHON = "/usr/bin/python3"
TIME_FORMAT = "wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M"
# Caminho, SHA-256 observado ANTES da campanha, entrada, linha e expressão
# da assertiva explícita, mensagem histórica. Nenhuma seleção por resultado novo.
MODELS = [
    ('instrumentados/esbmc/01_lei_de_ohm_original_p01.py', 'c25568a19eb82cef8b93367211d32bc78ab1b7309bd59773d078074fab972234', 'corrente', 12, 'denominador != 0.0', 'P01: divisao por zero'),
    ('instrumentados/esbmc/01_lei_de_ohm_mutante_p01.py', 'f98b79cefa4a58615e812177adfc55d1013487d108c92138b2141d11465eae9f', 'corrente', 12, 'denominador != 0.0', 'P01: divisao por zero'),
    ('instrumentados/esbmc/02_divisor_original_p02_duas_variaveis.py', '7ef4ca2a57a971011d62f3939bbcb2e6ca388e6b0305bb78810fc8ac4d0594ac', 'verificar_p02', 27, 'saida < 5.0', 'P02: tensao de saida invalida'),
    ('instrumentados/esbmc/02_divisor_mutante_p02_duas_variaveis.py', 'e3d85917b8906dd0229507b7f7e323c780b26ebf70c0767176167fc7bda9b691', 'verificar_p02', 27, 'saida < 5.0', 'P02: tensao de saida invalida'),
    ('instrumentados/esbmc/03_resistores_original_p03_indices.py', '5bc9b955dc4f05def0984063a4a1785c32cc17eb4e19fdc9370403fb8e8cc66d', 'verificar_p03', 36, 'equivalente > 0.0', 'P03: resistencia equivalente invalida'),
    ('instrumentados/esbmc/03_resistores_mutante_p03_indices.py', '1064de319ee644e649282c82d36f8a06e0f6e2ae08c62afe36866bf74e1f68db', 'verificar_p03', 36, 'equivalente > 0.0', 'P03: resistencia equivalente invalida'),
    ('instrumentados/esbmc/04_wheatstone_original_p04.py', '1ea49b7d1b421d30994c0bb198a63c53540e404aa22f6d0b5ddbff86465ea08e', 'verificar_p04', 45, 'vout == 0.0', 'P04: ponte balanceada com tensao nao nula'),
    ('instrumentados/esbmc/04_wheatstone_mutante_p04.py', 'd5651ab0650b144db4365f7decfb65d8d76aecf4f124f35cc8eca1f2cc6704c5', 'verificar_p04', 45, 'vout == 0.0', 'P04: ponte balanceada com tensao nao nula'),
    ('instrumentados/esbmc/05_rc_original_p05_dominio.py', '2d4b4afaf9a7be22eba6105095e53615841b69912a62f015b551e6ed0dd28ef6', 'verificar_p05', 20, 'not 1.0 <= vfonte <= 24.0 or tensao_carga(vfonte) == 0.0', 'P05: tensao inicial de carga diferente de zero'),
    ('instrumentados/esbmc/05_rc_mutante_p05_dominio.py', '4bba05a1e41e0b5ad2ede6b107ba2c99c7799188a297778db312ee36a82b3c01', 'verificar_p05', 20, 'not 1.0 <= vfonte <= 24.0 or tensao_carga(vfonte) == 0.0', 'P05: tensao inicial de carga diferente de zero'),
    ('instrumentados/esbmc/09_rl_original_p09_dominio.py', '65fee2f15dde7e8eafaec99e2fcb6e38139906a204af097684b27b5972b0239a', 'verificar_p09', 25, 'not 1.0 <= v <= 48.0 or corrente_crescimento(v, 12.0) == 0.0', 'P09: corrente inicial diferente de zero'),
    ('instrumentados/esbmc/09_rl_mutante_p09_dominio.py', '09fa6bf177cff76cd15c56892a09c21b45e68f4c7ba57bd271a6a30cee4afd38', 'verificar_p09', 25, 'not 1.0 <= v <= 48.0 or corrente_crescimento(v, 12.0) == 0.0', 'P09: corrente inicial diferente de zero'),
    ('instrumentados/esbmc/12_potencia_original_p12_dominio.py', '8d7f9682cd2739097102b1bface5a95544d632a561ddc96a9dbbb9732350a40d', 'verificar_p12', 30, 'not 0.5 <= fp <= 1.0 or 0.0 <= potencia_ativa(220.0, 10.0, fp) <= potencia_aparente(220.0, 10.0)', 'P12: potencia ativa fora do limite fisico'),
    ('instrumentados/esbmc/12_potencia_mutante_p12_dominio.py', '3d1bba73d4fe14bc09d1edbe01259fdd9277119df05bd2f13f00f0166b03b908', 'verificar_p12', 30, 'not 0.5 <= fp <= 1.0 or 0.0 <= potencia_ativa(220.0, 10.0, fp) <= potencia_aparente(220.0, 10.0)', 'P12: potencia ativa fora do limite fisico'),
    ('instrumentados/esbmc/15_transformador_original_p15_dominio.py', '2f6afc059c2a057fb6a0831fcff667a3d3f9f44ce8d6278393157782bc482069', 'verificar_p15', 24, 'not 110.0 <= vp <= 440.0 or 0.0 < tensao_secundaria(vp, 1000, 200) < vp', 'P15: tensao secundaria fora do limite fisico'),
    ('instrumentados/esbmc/15_transformador_mutante_p15_dominio.py', '0cc2f80ae745882ff6cbe9248e53ac70744f41ee610f9b4df152382e572beab0', 'verificar_p15', 24, 'not 110.0 <= vp <= 440.0 or 0.0 < tensao_secundaria(vp, 1000, 200) < vp', 'P15: tensao secundaria fora do limite fisico'),
    ('instrumentados/esbmc/18_motor_original_p18_dominio.py', '8fec2fa4f26df420df07dd3d079b5da7e5adc4f9840de1b043db0d659b87e7dc', 'verificar_p18', 26, 'not 1500 <= nr <= 1799 or 0.0 < escorregamento(1800.0, nr) < 1.0', 'P18: escorregamento fora do limite fisico'),
    ('instrumentados/esbmc/18_motor_mutante_p18_dominio.py', 'd9773becea90ffdec70a46a2f628886b7a0c2ba211eed6842b1fb91d951d26fe', 'verificar_p18', 26, 'not 1500 <= nr <= 1799 or 0.0 < escorregamento(1800.0, nr) < 1.0', 'P18: escorregamento fora do limite fisico'),
    ('instrumentados/esbmc/22_zener_original_p22_dominio.py', 'a1aadaddf4145d802e220feca56c23b0504833aed31dba61a263ccd63e46ca39', 'verificar_p22', 49, '0.0 < iz < ir', 'P22: corrente Zener fora do limite fisico'),
    ('instrumentados/esbmc/22_zener_mutante_p22_dominio.py', 'debf242789b34aacd1d188c2e6047521a37c9c1961ef1acf6b84c1bf183c424e', 'verificar_p22', 49, '0.0 < iz < ir', 'P22: corrente Zener fora do limite fisico'),
    ('instrumentados/esbmc/25_ampop_original_p25_dominio.py', 'f66e379a4852b737c14c4f7d7d4916530b1dd0957a0dcfe29d19d6571f174e56', 'verificar_p25', 29, 'ganho < 0.0', 'P25: ganho inversor nao negativo'),
    ('instrumentados/esbmc/25_ampop_mutante_p25_dominio.py', '791cb6ec5dabcc02e73597f3ee967eac5d4e229ae4c472a7f6104f9c4bea0e88', 'verificar_p25', 29, 'ganho < 0.0', 'P25: ganho inversor nao negativo'),
    ('instrumentados/esbmc/28_adc_original_p28_c5.py', '9c015574f6a3349dbdac0f7e93934d9529372df9219852ecf73284aa7f0af0d5', 'verificar_p28', 55, '0 <= codigo <= 4095', 'P28: codigo ADC fora do limite permitido'),
    ('instrumentados/esbmc/28_adc_mutante_p28_c5.py', 'c88e32eae287de778accb9767ee6f20fba76649a6bc1d4232d3e9f4f34a5f56d', 'verificar_p28', 55, '0 <= codigo <= 4095', 'P28: codigo ADC fora do limite permitido'),
    ('instrumentados/esbmc/31_rms_original_p31_dominio.py', '2e768678f59d24643a0730c1a08ed9602e3bfff0d6d2e2352b12040954c117fe', 'verificar_p31', 45, 'radicando >= 0.0', 'P31: argumento negativo na raiz quadrada RMS'),
    ('instrumentados/esbmc/31_rms_mutante_p31_dominio.py', 'eec1351e59bf1e64f9a14cc7bf9f3d25346cc0ad102fabb02855d7d5832d137b', 'verificar_p31', 45, 'radicando >= 0.0', 'P31: argumento negativo na raiz quadrada RMS'),
    ('instrumentados/esbmc/35_sobrecorrente_original_p35_dominio.py', 'fd07bf5708e223eb33c34a9d7c1ec3b59fa016f07fa84d3e869f0dccb821884e', 'verificar_p35', 33, 'corrente > pickup', 'P35: atuacao na fronteira singular'),
    ('instrumentados/esbmc/35_sobrecorrente_mutante_p35_dominio.py', '7073774bb00f0fe0fca4f7efb816fa45c259d6ceebc9344656de0dde95790cd9', 'verificar_p35', 33, 'corrente > pickup', 'P35: atuacao na fronteira singular'),
    ('instrumentados/esbmc/38_bateria_original_p38_c2.py', 'b8956b9f01d9b09fc120d20d3ecf1169c005d94345227e4c426d6c4bb6d0460b', 'verificar_p38', 27, 'soc_final <= soc_inicial', 'P38: aumento indevido do SOC durante descarga'),
    ('instrumentados/esbmc/38_bateria_mutante_p38_c2.py', '7c12f6643ded91fa8e4c189c466d61c677b62d8850391fda1e863b8c3715f3bd', 'verificar_p38', 27, 'soc_final <= soc_inicial', 'P38: aumento indevido do SOC durante descarga'),
    ('instrumentados/esbmc/39_mppt_original_p39_c2.py', '4d27ac87d4387aad8ecf59adbd4497ba5271c57a1657b9875aacf30361be9732', 'verificar_p39', 44, 'perturbacao < 0.0', 'P39: direcao incorreta da perturbacao MPPT'),
    ('instrumentados/esbmc/39_mppt_mutante_p39_c2.py', '30c5705b25dc55cac26a23585090e3777126485c9618d3328030e67f3424acff', 'verificar_p39', 44, 'perturbacao < 0.0', 'P39: direcao incorreta da perturbacao MPPT'),
]

def now():
    return datetime.now(timezone.utc).isoformat()


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def json_write(path, data):
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    temp.replace(path)


def capture(args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, stderr=subprocess.STDOUT,
                                   text=True, timeout=30).strip()


def manifest_read(path):
    result = {}
    for row in path.read_text(encoding="utf-8").splitlines():
        if not row.strip():
            continue
        digest, name = row.split(maxsplit=1)
        name = name.removeprefix("*").removeprefix("./")
        p = PurePosixPath(name)
        require(re.fullmatch(r"[0-9a-f]{64}", digest) is not None,
                f"Hash inválido: {row}")
        require(not p.is_absolute() and ".." not in p.parts and str(p) == name,
                f"Caminho inválido: {name}")
        require(name not in result, f"Entrada duplicada: {name}")
        result[name] = digest
    return result


def audit_files(root, manifest):
    for name, expected in manifest.items():
        p = root / name
        require(p.is_file() and p.resolve().is_relative_to(root),
                f"Arquivo ausente ou fora da raiz: {p}")
        require(sha(p) == expected, f"SHA-256 divergente: {p}")


def audit_archive(archive, manifest):
    require(sha(archive) == ARCHIVE_SHA, "Hash do arquivo congelado divergente")
    # Ler somente os membros listados, sem extrair caminhos do tar.
    with tarfile.open(archive, "r:gz") as tar:
        members = {}
        for member in tar.getmembers():
            name = member.name.removeprefix("./")
            if name in manifest:
                require(name not in members and member.isfile(),
                        f"Membro inválido ou duplicado: {name}")
                members[name] = member
        require(set(members) == set(manifest), "Inventário do tar incompleto")
        for name, digest in manifest.items():
            f = tar.extractfile(members[name])
            require(f is not None, f"Membro ilegível: {name}")
            with f:
                require(hashlib.file_digest(f, "sha256").hexdigest() == digest,
                        f"Hash do membro congelado divergente: {name}")


def plan_rows(root, manifest):
    rows = []
    for path, digest, function, line, expression, message in MODELS:
        require(manifest.get(path) == digest, f"Modelo não coincide com hash pré-fixado: {path}")
        tree = ast.parse((root / path).read_bytes(), filename=path)
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function]
        require(len(functions) == 1, f"Função alvo ausente: {path}:{function}")
        props = [n for n in ast.walk(functions[0]) if isinstance(n, ast.Assert)]
        require(len(props) == 1 and props[0].lineno == line and
                ast.unparse(props[0].test) == expression and
                isinstance(props[0].msg, ast.Constant) and props[0].msg.value == message,
                f"Propriedade divergente: {path}")
        program = "P" + Path(path).name[:2]
        variant = "mutante" if "_mutante_" in path else "original"
        rows.append(dict(program=program, variant=variant, source=path,
                         source_sha256=digest, function=function, assert_line=line,
                         assertion=expression, assertion_message=message,
                         case_dir=f"{program}_{variant}"))
    require(len(rows) == 32 and len({r["program"] for r in rows}) == 16,
            "Seleção inesperada")
    for program in {r["program"] for r in rows}:
        pair = [r for r in rows if r["program"] == program]
        require({r["variant"] for r in pair} == {"original", "mutante"} and
                len(pair) == 2 and pair[0]["assertion"] == pair[1]["assertion"] and
                pair[0]["function"] == pair[1]["function"], f"Par inconsistente: {program}")
    return rows


def classify(code, output):
    # Classificação operacional, não rótulo de defeito/mutante eliminado.
    if code == 124:
        return "TIMEOUT"
    if code == 137 or code == -9:
        return "SIGKILL_CAUSA_INDETERMINADA"
    if code == 134 or code == -6:
        return "SIGABRT"
    success = bool(re.search(r"(?m)^\s*VERIFICATION SUCCESSFUL\s*$", output))
    failed = bool(re.search(r"(?m)^\s*VERIFICATION FAILED\s*$", output))
    if code == 0 and success and not failed:
        return "SUCCESSFUL"
    if code == 1 and failed and not success:
        return "FAILED_REVISAR_PROPRIEDADE"
    return "INCONCLUSIVO_OUTRO"


def write_results(out, rows):
    json_write(out / "results.json", rows)
    fields = ["program", "variant", "source", "source_sha256", "function",
              "assert_line", "assertion", "assertion_message", "case_dir",
              "start", "end", "exit_code", "status", "wall_s", "user_s",
              "system_s", "max_rss_kib", "target_message_in_log", "unwinding_in_log"]
    temp = out / "results.csv.tmp"
    with temp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(out / "results.csv")


def run_case(out, snapshot, row, binary, env):
    case = out / row["case_dir"]
    case.mkdir()
    command = [
        "/usr/bin/time", "-o", str(case / "time.txt"), "-f", TIME_FORMAT,
        "/usr/bin/timeout", "-k", f"{KILL_AFTER}s", f"{TIMEOUT}s",
        "/usr/bin/prlimit", f"--as={AS_BYTES}", "--",
        str(binary), "--python", PYTHON, "--z3", "--floatbv",
        "--unwind", str(UNWIND), "--color", "never",
        "--function", row["function"], "--assign-param-nondet", row["source"]
    ]
    (case / "command.txt").write_text(
        "cd " + shlex.quote(str(snapshot)) + "\n" + shlex.join(command) + "\n",
        encoding="utf-8")
    json_write(case / "command.json", {"cwd": str(snapshot), "argv": command})
    require(sha(snapshot / row["source"]) == row["source_sha256"], "Modelo alterado antes do teste")
    started = now()
    with (case / "stdout.log").open("wb") as stdout, (case / "stderr.log").open("wb") as stderr:
        proc = subprocess.run(command, cwd=snapshot, env=env, stdout=stdout, stderr=stderr,
                              check=False)
    ended = now()
    logs = [(name, (case / name).read_text(encoding="utf-8", errors="replace"))
            for name in ("stdout.log", "stderr.log")]
    combined = "\n".join(body for _, body in logs)
    status = classify(proc.returncode, combined)
    metrics = {}
    if (case / "time.txt").exists():
        for key, val in re.findall(r"(?m)^(wall_s|user_s|system_s|max_rss_kib)=([^\n]+)", 
                                    (case / "time.txt").read_text()):
            metrics[key] = val.strip()
    result = dict(row, start=started, end=ended, exit_code=proc.returncode, status=status,
                  target_message_in_log=row["assertion_message"] in combined,
                  unwinding_in_log=bool(re.search("unwinding assertion", combined, re.I)),
                  **metrics)
    # A mensagem pode aparecer no inventário de claims; não significa que falhou.
    json_write(case / "result.json", result)
    relevant = re.compile(r"violated property|counterexample|verification (?:failed|successful)|"
                          r"unwinding assertion|ZeroDivisionError|Solving with solver|"
                          r"unsupported|not supported|exception|assertion|error:", re.I)
    with (case / "diagnostic.txt").open("w", encoding="utf-8") as f:
        for name, body in logs:
            lines = body.splitlines()
            keep = set()
            for i, ln in enumerate(lines):
                if relevant.search(ln) or row["assertion_message"] in ln:
                    keep.update(range(max(0, i - 2), min(len(lines), i + 5)))
            for i in sorted(keep):
                f.write(f"{name}:{i+1}: {lines[i]}\n")
    require(sha(snapshot / row["source"]) == row["source_sha256"], "Modelo alterado durante o teste")
    return result


def manifest_write(out):
    files = sorted(p for p in out.rglob("*") if p.is_file()
                   and p != out / "SHA256SUMS.txt")
    (out / "SHA256SUMS.txt").write_text(
        "".join(f"{sha(p)}  {p.relative_to(out).as_posix()}\n" for p in files),
        encoding="utf-8")


def main():
    home = Path.home() / "mestrado"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=home / "benchmark_verificacao_python_v1")
    parser.add_argument("--repo", type=Path, default=home / "esbmc-python_2.0")
    parser.add_argument("--freeze", type=Path, default=home / "congelamento_ce05_e_20261216T013002Z")
    parser.add_argument("--binary", type=Path,
                        default=home / "ferramentas/esbmc-8.8/release/release/bin/esbmc")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--plan-only", action="store_true", help="Somente auditoria; não executa ESBMC nos modelos")
    args = parser.parse_args()
    root, repo, freeze, binary = (p.expanduser().resolve() for p in
                                  (args.root, args.repo, args.freeze, args.binary))
    output = (args.output or (root / "resultados")).expanduser().resolve()
    require(capture(["git", "rev-parse", "HEAD"], repo) == BASE_COMMIT,
            "Commit base divergente; não altere o Git para contornar a auditoria")
    require(not capture(["git", "status", "--porcelain", "--untracked-files=no"], repo),
            "Há alterações em arquivos rastreados no Git")
    git_manifest = manifest_read(repo / "SHA256SUMS.txt")
    require(len(git_manifest) == 135, "Manifesto Git base inesperado")
    audit_files(repo, git_manifest)
    freeze_manifest_path = freeze / "SHA256SUMS.txt"
    archive = freeze / "propriedades_congeladas.tar.gz"
    freeze_manifest = manifest_read(freeze_manifest_path)
    require(len(freeze_manifest) == 108 and
            sum(n.startswith("instrumentados/esbmc/") and n.endswith(".py")
                for n in freeze_manifest) == 107 and "scripts/ce03_d.py" in freeze_manifest,
            "Congelamento divergente: esperados 107 modelos + 1 script")
    audit_files(root, freeze_manifest)
    audit_archive(archive, freeze_manifest)
    rows = plan_rows(root, freeze_manifest)
    require(binary.is_file() and sha(binary) == BINARY_SHA, "Binário ESBMC diferente do auditado")
    version = capture([str(binary), "--version"])
    require("ESBMC version 8.8.0" in version, f"Versão inesperada: {version}")
    python_version = capture([PYTHON, "--version"])
    require(python_version == "Python 3.12.3", f"Python inesperado: {python_version}")
    for tool in ("/usr/bin/time", "/usr/bin/timeout", "/usr/bin/prlimit"):
        require(os.access(tool, os.X_OK), f"Ferramenta ausente: {tool}")
    print("AUDITORIA APROVADA: Git 135/135, congelamento 108/108, tar e binário íntegros.", flush=True)
    for r in rows:
        print(f'{r["program"]} {r["variant"]:8} {r["function"]} {r["source"]}', flush=True)
    print(f"PLANO: {len(rows)} execuções | 900 s + 5 s | unwind 20 | AS 4 GiB | Z3/floatbv", flush=True)
    if args.plan_only:
        return 0

    run_id = datetime.now(timezone.utc).strftime("CE05-E_%Y%m%dT%H%M%S%fZ")
    out = output / run_id
    out.mkdir(parents=True, exist_ok=False)
    snapshot = out / "snapshot"
    snapshot.mkdir()
    # Os 32 modelos são autocontidos. Guardar também a fonte congelada completa
    # e seu manifesto para publicação e auditoria, sem alterar os bytes.
    shutil.copy2(archive, out / archive.name)
    shutil.copy2(freeze_manifest_path, out / "SHA256SUMS_congelamento.txt")
    shutil.copy2(Path(__file__).resolve(), out / "ce05_e.py")
    for r in rows:
        dst = snapshot / r["source"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / r["source"], dst)
        require(sha(dst) == r["source_sha256"], f"Cópia divergente: {dst}")
    require(sha(out / archive.name) == ARCHIVE_SHA, "Cópia do tar divergente")
    json_write(out / "plan.json", rows)
    env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    metadata = dict(campaign="CE05-E", start=now(), complete=False, base_commit=BASE_COMMIT,
                    root=str(root), repo=str(repo), freeze=str(freeze), archive_sha256=ARCHIVE_SHA,
                    freeze_manifest_sha256=sha(freeze_manifest_path), binary=str(binary),
                    binary_sha256=BINARY_SHA, version=version, python=PYTHON, python_version=python_version,
                    core_tools={t: capture([t, "--version"]).splitlines()[0]
                                for t in ("/usr/bin/time", "/usr/bin/timeout", "/usr/bin/prlimit")},
                    timeout_s=TIMEOUT, kill_after_s=KILL_AFTER, unwind=UNWIND,
                    address_space_bytes=AS_BYTES, solver="Z3 (versão efetiva nos logs)",
                    floatbv=True, multi_property=False, planned_runs=len(rows),
                    cwd=str(snapshot), environment={k: env[k] for k in
                    ("PATH", "LC_ALL", "LANG", "PYTHONHASHSEED", "PYTHONDONTWRITEBYTECODE")},
                    note="Modelos instrumentados históricos; resultados não equivalem a verificação integral dos programas.")
    json_write(out / "metadata.json", metadata)
    results = []
    write_results(out, results)
    print("DIRETORIO=" + str(out), flush=True)
    exit_status = 0
    try:
        for i, row in enumerate(rows, 1):
            print(f"[{i:02d}/32] {row['case_dir']} início {now()}", flush=True)
            result = run_case(out, snapshot, row, binary, env)
            results.append(result)
            write_results(out, results)
            print(f"  {result['status']} rc={result['exit_code']} "
                  f"wall={result.get('wall_s', '?')} s", flush=True)
    except KeyboardInterrupt:
        metadata["interruption"] = "KeyboardInterrupt"
        exit_status = 130
    except Exception as exc:
        metadata["interruption"] = repr(exc)
        print(f"ERRO: {exc}", file=sys.stderr, flush=True)
        exit_status = 2
    finally:
        try:
            audit_files(root, freeze_manifest)
            audit_files(repo, git_manifest)
            audit_files(snapshot, {r["source"]: r["source_sha256"] for r in rows})
            require(sha(binary) == BINARY_SHA, "Binário alterado")
            require(capture(["git", "rev-parse", "HEAD"], repo) == BASE_COMMIT, "Commit alterado")
            require(sha(out / archive.name) == ARCHIVE_SHA, "Arquivo de congelamento copiado alterado")
            require(sha(freeze_manifest_path) == metadata["freeze_manifest_sha256"],
                    "Manifesto de congelamento alterado")
            metadata["source_integrity_after"] = True
        except Exception as exc:
            metadata["source_integrity_after"] = False
            metadata["audit_error"] = repr(exc)
            exit_status = 2
        metadata.update(end=now(), completed_runs=len(results), 
                        complete=len(results) == len(rows) and exit_status == 0,
                        counts=dict(Counter(r["status"] for r in results)))
        json_write(out / "metadata.json", metadata)
        write_results(out, results)
        # Um par incompleto permanece incompleto, nunca recebe rótulo de detecção.
        by_case = {r["case_dir"]: r for r in results}
        pairs = [{"program": p,
                  "original": by_case.get(p + "_original", {}).get("status", "NAO_EXECUTADO"),
                  "mutante": by_case.get(p + "_mutante", {}).get("status", "NAO_EXECUTADO")}
                 for p in sorted({r["program"] for r in rows})]
        json_write(out / "pairs.json", pairs)
        with (out / "diagnosticos_ce05_e.txt").open("w", encoding="utf-8") as f:
            f.write("Resultados operacionais; confirmar propriedade violada e reproduzir contraexemplo.\n")
            for r in results:
                f.write(f"{r['case_dir']} {r['status']} rc={r['exit_code']} "
                        f"wall_s={r.get('wall_s', '?')}\n")
                f.write(f"  Propriedade alvo: linha {r['assert_line']}: {r['assertion']}\n")
                # Resumo curto, logs/diagnóstico completos em cada diretório.
                diagnostic = out / r["case_dir"] / "diagnostic.txt"
                for line in diagnostic.read_text(encoding="utf-8").splitlines():
                    if re.search(r"violated property|VERIFICATION |ZeroDivisionError|"
                                 r"Solving with solver Z3 v|FAILED\s+\[|unsupported|not supported", line, re.I):
                        if "Solving with solver" not in line:
                            f.write("  " + line + "\n")
                f.write("\n")
        manifest_write(out)
    print(json.dumps(metadata["counts"], ensure_ascii=False), flush=True)
    print(f"COMPLETA={metadata['complete']} INTEGRIDADE={metadata['source_integrity_after']}", flush=True)
    print("DIRETORIO=" + str(out), flush=True)
    return exit_status


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"CE05-E abortada: {exc}", file=sys.stderr)
        sys.exit(2)
