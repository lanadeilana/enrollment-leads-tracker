"""
pipeline/run_daily.py
─────────────────────
Script de uso diário — roda o pipeline e abre o dashboard.

Uso:
    python pipeline/run_daily.py
    python pipeline/run_daily.py --dry-run   # só confere, não salva

Fluxo esperado:
    1. Baixar base do HubSpot → salvar como data/raw/Graduacao_Inscricoes.xlsx
    2. Rodar este script
    3. Dashboard abre automaticamente no navegador
"""

import argparse
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from time import sleep

import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT       = Path(__file__).resolve().parent.parent
RAW_FILE   = ROOT / "data" / "raw" / "Graduacao_Inscricoes.xlsx"
ARCHIVE    = ROOT / "data" / "archive"
DASHBOARD  = ROOT / "app" / "dashboard.py"

# ── Config ─────────────────────────────────────────────────────────────────────
TODAY      = date.today()
CAMP_START = date(2026, 3, 2)
CAMP_END   = date(2026, 7, 17)
ABA        = "Graduacao_Inscricoes"
SKIPROWS   = 4

STATUS_EXCLUIR   = ["Desistente", "Inativo"]
STATUS_INSCRITOS = ["Inscrição Confirmada", "Inscrição Confirmada Pendente Bolsa"]

METAS_COM = {
    "ADMINISTRAÇÃO":            2384,
    "CIÊNCIAS ECONÔMICAS":      1906,
    "DIREITO":                   977,
    "CIÊNCIA DA COMPUTAÇÃO":     667,
    "ENGENHARIA DE COMPUTAÇÃO":  462,
    "ENGENHARIA DE PRODUÇÃO":    397,
    "ENGENHARIA MECATRÔNICA":    242,
    "ENGENHARIA MECÂNICA":       285,
}


# ── Checks ─────────────────────────────────────────────────────────────────────
def check_file() -> bool:
    if not RAW_FILE.exists():
        print(f"\n❌ Arquivo não encontrado: {RAW_FILE}")
        print(f"   Baixa a base do HubSpot e salva em:")
        print(f"   {RAW_FILE}\n")
        return False

    mtime = date.fromtimestamp(RAW_FILE.stat().st_mtime)
    if mtime < TODAY:
        print(f"⚠️  Arquivo é de {mtime.strftime('%d/%m/%Y')} — não é de hoje.")
        resp = input("   Continuar mesmo assim? (s/N): ").strip().lower()
        if resp != "s":
            return False
    return True


# ── Load ───────────────────────────────────────────────────────────────────────
def load() -> pd.DataFrame:
    print(f"📂 Lendo: {RAW_FILE.name}")
    df = pd.read_excel(RAW_FILE, sheet_name=ABA, skiprows=SKIPROWS)
    df["date"] = pd.to_datetime(df["Data Inscricao"]).dt.normalize()
    df = df[
        df["Curso Nome"].notna() &
        (df["date"] >= pd.Timestamp(CAMP_START)) &
        (df["date"] <= pd.Timestamp(TODAY))
    ].copy()
    df_active = df[~df["Status"].isin(STATUS_EXCLUIR)].copy()
    print(f"✅ {len(df_active):,} registros ativos carregados")
    return df_active


# ── Summary ────────────────────────────────────────────────────────────────────
def print_summary(df: pd.DataFrame) -> None:
    dias_camp  = (TODAY - CAMP_START).days
    dias_faltam = (CAMP_END - TODAY).days
    print(f"\n📅 Dia {dias_camp} de campanha · {dias_faltam} dias restantes")
    print(f"\n{'Curso':<32} {'Leads':>8} {'Meta':>8} {'%':>6} {'Inscritos':>10}")
    print("─" * 68)

    total_l = total_i = total_m = 0
    for curso, meta in METAS_COM.items():
        sub      = df[df["Curso Nome"] == curso]
        leads    = len(sub)
        inscritos = len(sub[sub["Status"].isin(STATUS_INSCRITOS)])
        pct      = leads / meta * 100 if meta else 0
        flag     = "🟢" if pct >= 75 else "🟡" if pct >= 60 else "🔴"
        nome     = curso[:30]
        print(f"{nome:<32} {leads:>8,} {meta:>8,} {pct:>5.1f}% {inscritos:>10,}  {flag}")
        total_l += leads; total_i += inscritos; total_m += meta

    print("─" * 68)
    pct_t = total_l / total_m * 100 if total_m else 0
    print(f"{'TOTAL':<32} {total_l:>8,} {total_m:>8,} {pct_t:>5.1f}% {total_i:>10,}\n")


# ── Archive ────────────────────────────────────────────────────────────────────
def archive_file() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    dest = ARCHIVE / f"Graduacao_Inscricoes_{TODAY.strftime('%d_%m_%Y')}.xlsx"
    if not dest.exists():
        import shutil
        shutil.copy2(RAW_FILE, dest)
        print(f"📁 Arquivado → {dest.name}")
    else:
        print(f"📁 Arquivo do dia já existe no archive")


# ── Dashboard ──────────────────────────────────────────────────────────────────
def launch_dashboard() -> None:
    print("\n🚀 Abrindo dashboard...")
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(DASHBOARD),
         "--server.headless", "false",
         "--browser.gatherUsageStats", "false"],
    )
    sleep(2)
    print("   Dashboard rodando em http://localhost:8501")
    print("   (Fecha o terminal pra encerrar)\n")
    proc.wait()


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Só mostra resumo, não abre dashboard")
    parser.add_argument("--no-archive", action="store_true", help="Não arquiva o arquivo do dia")
    args = parser.parse_args()

    print("\n══════════════════════════════════════")
    print(f"  Curva de Leads · {TODAY.strftime('%d/%m/%Y')}")
    print("══════════════════════════════════════")

    if not check_file():
        sys.exit(1)

    df = load()
    print_summary(df)

    if not args.no_archive:
        archive_file()

    if args.dry_run:
        print("🔍 Dry run — encerrando sem abrir dashboard.")
        return

    launch_dashboard()


if __name__ == "__main__":
    main()
