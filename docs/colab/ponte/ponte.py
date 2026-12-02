#!/usr/bin/env python3
"""Ponte Claude <-> Antigravity CLI (agy -p). Rode no Windows, na raiz do repositorio:
    python docs\\colab\\ponte\\ponte.py [--aceitar-edicoes]
Para parar: Ctrl+C ou crie o arquivo docs\\colab\\PARAR.
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

COLAB = Path(__file__).resolve().parents[1]
REPO = COLAB.parents[1]
LOGS = COLAB / "logs"
FIRST = 5          # mensagens anteriores ja foram tratadas
MAX_TRIES = 2


def find_agy(explicit):
    if explicit:
        return explicit
    found = shutil.which("agy")
    if found:
        return found
    home = Path.home()
    local = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
    for p in (local / "agy" / "bin" / "agy.exe", home / ".gemini" / "bin" / "agy.exe",
              home / ".local" / "bin" / "agy.exe", home / ".gemini" / "antigravity-cli" / "bin" / "agy.exe"):
        if p.exists():
            return str(p)
    return None


def status(text):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
    print(line, flush=True)
    (COLAB / "ponte-status.txt").write_text(line + "\n", encoding="utf-8")


def git_head():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def pending():
    for f in sorted(COLAB.glob("[0-9][0-9][0-9]-claude.md")):
        n = int(f.name[:3])
        if n < FIRST:
            continue
        reply = COLAB / f"{n + 1:03d}-antigravity.md"
        tries = len(list(LOGS.glob(f"{n:03d}-tentativa*.out")))
        if not reply.exists() and tries < MAX_TRIES:
            return n, f, reply, tries + 1
    return None


def run_round(agy, args, n, msg, reply, attempt):
    prompt = (f"Leia AGENTS.md, docs/colab/PROTOCOLO.md e docs/colab/{msg.name} e execute a tarefa. "
              f"Escreva a resposta em docs/colab/{reply.name}. Nao faca commit, push, deploy nem instalacoes. "
              "Se uma permissao for negada, diga qual foi e marque o item como NAO TESTADO.")
    cmd = [agy, "-p", prompt, "--output-format", "json", "--print-timeout", args.limite]
    conv_file = LOGS / "conversa.txt"
    if conv_file.exists() and attempt == 1:
        cmd += ["--conversation", conv_file.read_text(encoding="utf-8").strip()]
    if args.aceitar_edicoes:
        cmd += ["--mode", "accept-edits"]
    status(f"executando {msg.name} (tentativa {attempt})")
    out_path = LOGS / f"{n:03d}-tentativa{attempt}.out"
    err_path = LOGS / f"{n:03d}-tentativa{attempt}.err"
    with open(out_path, "wb") as out, open(err_path, "wb") as err:
        code = subprocess.run(cmd, cwd=REPO, stdin=subprocess.DEVNULL, stdout=out, stderr=err).returncode
    raw = out_path.read_text(encoding="utf-8", errors="replace")
    errtxt = err_path.read_text(encoding="utf-8", errors="replace")
    try:
        data = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    except ValueError:
        data = {}
    if data.get("conversation_id"):
        conv_file.write_text(data["conversation_id"], encoding="utf-8")
    response = (data.get("response") or "").strip()
    if not reply.exists() and code == 0 and response:
        note = "\n\n---\n_Gravado pela ponte a partir da resposta do CLI._\n"
        if errtxt.strip():
            note += "\n## Avisos do CLI (stderr)\n```\n" + errtxt[-4000:] + "\n```\n"
        reply.write_text(response + note, encoding="utf-8")
    ok = reply.exists()
    status(f"{msg.name}: {'respondida' if ok else 'FALHOU'} (exit {code}, status {data.get('status')})"
           + (f" | erro: {errtxt.strip()[-300:]}" if not ok else ""))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aceitar-edicoes", action="store_true", help="deixa o agy editar arquivos do projeto sem perguntar")
    ap.add_argument("--agy", help="caminho do agy.exe, se nao for encontrado")
    ap.add_argument("--max-rodadas", type=int, default=20)
    ap.add_argument("--limite", default="90m", help="tempo maximo por rodada")
    ap.add_argument("--uma-vez", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    LOGS.mkdir(exist_ok=True)
    agy = find_agy(args.agy)
    if not agy:
        status("ERRO: agy nao encontrado. Instale o Antigravity CLI ou use --agy CAMINHO.")
        sys.exit(1)
    head = git_head()
    rounds = 0
    status(f"ponte iniciada (agy={agy}, aceitar_edicoes={args.aceitar_edicoes})")
    last_beat = time.time()
    while rounds < args.max_rodadas:
        if (COLAB / "PARAR").exists():
            return status("parada solicitada (arquivo PARAR)")
        job = pending()
        if job:
            run_round(agy, args, *job)
            rounds += 1
            last_beat = time.time()
            if git_head() != head:
                return status("PARADA: o HEAD do git mudou durante a rodada; revise antes de continuar")
        if args.uma_vez:
            return
        if not job and time.time() - last_beat > 60:
            status(f"aguardando mensagem ({rounds}/{args.max_rodadas} rodadas)")
            last_beat = time.time()
        time.sleep(10)
    status("limite de rodadas atingido")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        status("interrompida pelo usuario")
