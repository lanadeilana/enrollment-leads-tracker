"""
pipeline/update_leads.py
────────────────────────
Daily pipeline update: reads the raw enrollment base, computes cumulative
lead and enrollment curves, and writes results back to the tracking Excel file.

Usage:
    python pipeline/update_leads.py
    python pipeline/update_leads.py --file path/to/base.xlsx
    python pipeline/update_leads.py --dry-run   # preview without saving

Designed for: Brazilian higher-education enrollment funnels (vestibular).
Data: replace sample file with your real daily export.
"""

import argparse
import os
import sys
from datetime import date, timedelta

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

# ── Configuration ──────────────────────────────────────────────────────────────
TODAY      = date.today()
CAMP_START = date(2026, 3, 2)
CAMP_END   = date(2026, 7, 17)

COL_DATA   = "Data Inscricao"
COL_CURSO  = "Curso Nome"
COL_TREIN  = "Treineiro"
COL_STATUS = "Status"
COL_CPF    = "CPF"
ABA_2026   = "Graduacao_Inscricoes"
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

CURSOS = list(METAS_COM.keys())

# ── I/O helpers ────────────────────────────────────────────────────────────────
def find_latest_file(base_dir: str) -> str | None:
    """Look for the most recent daily export in the last 30 days."""
    for days_back in range(30):
        d = TODAY - timedelta(days=days_back)
        path = os.path.join(base_dir, f"Graduacao_Inscricoes_{d.strftime('%d_%m_%Y')}.xlsx")
        if os.path.exists(path):
            if days_back > 0:
                print(f"⚠️  Today's file not found. Using: {path}")
            return path
    return None


def load_base(filepath: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load and clean raw enrollment file. Returns (df_clean, df_pipeline)."""
    print(f"📂 Loading: {filepath}")
    df_raw = pd.read_excel(filepath, sheet_name=ABA_2026, skiprows=SKIPROWS)
    df_raw["date"] = pd.to_datetime(df_raw[COL_DATA]).dt.normalize()
    df_raw = df_raw[
        df_raw[COL_CURSO].notna() &
        (df_raw["date"] >= pd.Timestamp(CAMP_START)) &
        (df_raw["date"] <= pd.Timestamp(TODAY))
    ].copy()
    df_pipeline = df_raw.copy()
    df_clean    = df_raw[~df_raw[COL_STATUS].isin(STATUS_EXCLUIR)].copy()
    print(f"✅ {len(df_clean):,} active records · {len(df_pipeline):,} total pipeline")
    return df_clean, df_pipeline


# ── Cumulative curves ──────────────────────────────────────────────────────────
def build_cumulative(df: pd.DataFrame, curso: str | None, treineiro: str | None) -> pd.Series:
    sub = df.copy()
    if curso:     sub = sub[sub[COL_CURSO] == curso]
    if treineiro: sub = sub[sub[COL_TREIN] == treineiro]
    full_range = pd.date_range(CAMP_START.isoformat(), CAMP_END.isoformat())
    return sub.groupby("date").size().reindex(full_range, fill_value=0).cumsum()


# ── Summary report (console) ───────────────────────────────────────────────────
def print_summary(df: pd.DataFrame) -> None:
    print(f"\n{'Course':<32} {'Leads':>8} {'Goal':>8} {'%':>6} {'Enrolled':>10}")
    print("─" * 68)
    total_leads = total_insc = total_meta = 0
    for curso in CURSOS:
        sub      = df[df[COL_CURSO] == curso]
        leads    = len(sub)
        inscritos= len(sub[sub[COL_STATUS].isin(STATUS_INSCRITOS)])
        meta     = METAS_COM[curso]
        pct      = leads / meta * 100 if meta else 0
        flag     = "🟢" if pct >= 75 else "🟡" if pct >= 60 else "🔴"
        print(f"{curso:<32} {leads:>8,} {meta:>8,} {pct:>5.1f}% {inscritos:>10,}  {flag}")
        total_leads += leads; total_insc += inscritos; total_meta += meta
    print("─" * 68)
    pct_total = total_leads / total_meta * 100 if total_meta else 0
    print(f"{'TOTAL':<32} {total_leads:>8,} {total_meta:>8,} {pct_total:>5.1f}% {total_insc:>10,}")


# ── Excel update ───────────────────────────────────────────────────────────────
def _label(d: date) -> str:
    months = {"Jan":"jan","Feb":"fev","Mar":"mar","Apr":"abr","May":"mai",
               "Jun":"jun","Jul":"jul","Aug":"ago","Sep":"set","Oct":"out",
               "Nov":"nov","Dec":"dez"}
    return f"{d.day:02d}/{months[d.strftime('%b')]}"


def update_excel(df: pd.DataFrame, excel_path: str, dry_run: bool = False) -> int:
    """Write cumulative values to tracking Excel. Returns cells updated."""
    if not os.path.exists(excel_path):
        print(f"❌ Excel not found: {excel_path}")
        return 0

    full_range  = pd.date_range(CAMP_START.isoformat(), CAMP_END.isoformat())
    updates     = 0
    wb          = load_workbook(excel_path)

    CURSOS_ABAS = [
        ("Todos", None,                        None),
        ("Todos", None,                        "Nao"),
        ("ADM",   "ADMINISTRAÇÃO",              None),
        ("ADM",   "ADMINISTRAÇÃO",              "Nao"),
        # ... add remaining mappings matching your workbook tabs
    ]

    for tab_name, curso, treineiro in CURSOS_ABAS:
        if tab_name not in wb.sheetnames:
            continue
        ws  = wb[tab_name]
        cum = build_cumulative(df, curso, treineiro)
        for row in ws.iter_rows(min_row=4):
            lbl = row[0].value
            if lbl is None:
                continue
            for d in full_range:
                if _label(d.date()) == str(lbl).strip() and d.date() <= TODAY:
                    val = int(cum.get(pd.Timestamp(d), 0))
                    row[3].value = val if val > 0 else None
                    updates += 1
                    break

    if not dry_run:
        wb.save(excel_path)
        print(f"💾 Saved → {excel_path}  ({updates:,} cells updated)")
    else:
        print(f"🔍 Dry run — would update {updates:,} cells")
    return updates


# ── CLI ────────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Update enrollment lead curves")
    parser.add_argument("--file",    help="Path to daily base .xlsx (auto-detected if omitted)")
    parser.add_argument("--excel",   default="Curva_Leads_2026_2_FINAL.xlsx", help="Tracking workbook to update")
    parser.add_argument("--dry-run", action="store_true", help="Preview without saving")
    args = parser.parse_args()

    filepath = args.file or find_latest_file("data/raw")
    if not filepath:
        print("❌ No daily base file found. Pass --file or drop it in data/raw/")
        sys.exit(1)

    df, _ = load_base(filepath)
    print_summary(df)

    if os.path.exists(args.excel):
        update_excel(df, args.excel, dry_run=args.dry_run)
    else:
        print(f"\nℹ️  Tracking Excel not found ({args.excel}) — skipping update.")
        print("   Drop your workbook there or pass --excel <path>")


if __name__ == "__main__":
    main()
