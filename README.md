# 📈 Enrollment Leads Tracker

> **[Português](#português) · [English](#english)**

---

## English

### What this is

An interactive dashboard and automated pipeline for tracking daily enrollment funnel performance — from lead generation to confirmed enrollment — across multiple undergraduate programs.

Built to replace a manual Excel update workflow with a Python pipeline and a Streamlit dashboard, reducing daily reporting time from ~30 minutes to a single command.

**Business context:**
Higher-education enrollment campaigns run for ~75 days. Each day, a raw base file is exported from the CRM with all candidate registrations. This tool reads that file, computes cumulative lead curves by course, tracks progress against goals, and visualizes the full pipeline by status — enabling faster decisions on budget reallocation and CRM actions.

---

### What it does

| Feature | Description |
|---|---|
| 📈 Lead curves | Cumulative leads by course over the campaign period |
| 🎯 Goal progress | Leads vs. target with color-coded status (on track / at risk / behind) |
| 🔄 Pipeline breakdown | Stacked view by enrollment status (incomplete, confirmed, pending, etc.) |
| ⚙️ Daily update script | CLI that reads the daily export and refreshes the tracking workbook |
| 🔒 Synthetic data | Bundled demo data — no real student information ever committed |

---

### Tech stack

- **Python** · pandas · numpy · openpyxl
- **Streamlit** · Plotly (dashboard)
- **Data source**: CRM daily export (.xlsx)

---

### Project structure

```
enrollment-leads-tracker/
├── app/
│   └── dashboard.py          # Streamlit dashboard
├── pipeline/
│   └── update_leads.py       # Daily update script (CLI)
├── data/
│   ├── generate_synthetic.py # Generates safe demo data
│   └── sample/
│       └── base_diaria_SYNTHETIC.xlsx
├── requirements.txt
└── README.md
```

---

### How to run

**1. Clone and install**
```bash
git clone https://github.com/YOUR_USERNAME/enrollment-leads-tracker.git
cd enrollment-leads-tracker
pip install -r requirements.txt
```

**2. Generate synthetic data (first time)**
```bash
python data/generate_synthetic.py
```

**3. Run the dashboard**
```bash
streamlit run app/dashboard.py
```

**4. Run the daily pipeline update**
```bash
# Auto-detect today's file in data/raw/
python pipeline/update_leads.py

# Or specify a file
python pipeline/update_leads.py --file path/to/base.xlsx

# Preview without saving
python pipeline/update_leads.py --dry-run
```

---

### Using with real data

1. Drop your daily export in `data/raw/` — named `Graduacao_Inscricoes_DD_MM_YYYY.xlsx`
2. In the dashboard sidebar, select **"Upload real file"** and upload your export
3. All real data files are gitignored — they never leave your machine

---

### Key design decisions

- **Cumulative curves** rather than daily deltas — more useful for campaign pacing decisions
- **Goal progress as % of target** (not absolute) — allows cross-course comparison despite different sizes
- **Status-based pipeline** distinguishes leads that are enrolled vs. still in process vs. dropped
- **Synthetic data bundled** — the project is fully runnable without any real data

---

## Português

### O que é isso

Um dashboard interativo e pipeline automatizado para acompanhamento diário do funil de captação — desde a geração de lead até a inscrição confirmada — em múltiplos cursos de graduação.

Construído para substituir um processo manual de atualização de Excel por um pipeline em Python e um dashboard em Streamlit, reduzindo o tempo de reporte diário de ~30 minutos para um único comando.

**Contexto de negócio:**
Campanhas de captação do vestibular têm duração de ~75 dias. Todos os dias, uma base bruta é exportada do CRM com todas as candidaturas. Essa ferramenta lê esse arquivo, calcula as curvas acumuladas de leads por curso, acompanha o progresso em relação às metas e visualiza o pipeline completo por status — permitindo decisões mais rápidas sobre realocação de verba e ações de CRM.

---

### O que faz

| Funcionalidade | Descrição |
|---|---|
| 📈 Curvas de leads | Leads acumulados por curso ao longo da campanha |
| 🎯 Progresso de meta | Leads vs. meta com status por cor (no ritmo / em risco / abaixo) |
| 🔄 Pipeline por status | Visão empilhada por status de inscrição |
| ⚙️ Script de atualização | CLI que lê o export diário e atualiza a planilha de acompanhamento |
| 🔒 Dados sintéticos | Demo sem nenhum dado real de candidato |

---

### Stack

- **Python** · pandas · numpy · openpyxl
- **Streamlit** · Plotly (dashboard)
- **Fonte de dados**: export diário do CRM (.xlsx)

---

### Como rodar

**1. Clonar e instalar**
```bash
git clone https://github.com/SEU_USUARIO/enrollment-leads-tracker.git
cd enrollment-leads-tracker
pip install -r requirements.txt
```

**2. Gerar dados sintéticos (primeira vez)**
```bash
python data/generate_synthetic.py
```

**3. Rodar o dashboard**
```bash
streamlit run app/dashboard.py
```

**4. Rodar o pipeline de atualização diária**
```bash
# Detecta automaticamente o arquivo do dia em data/raw/
python pipeline/update_leads.py

# Ou especifica o arquivo
python pipeline/update_leads.py --file caminho/para/base.xlsx

# Visualizar sem salvar
python pipeline/update_leads.py --dry-run
```

---

### Usando com dados reais

1. Coloca o export do dia em `data/raw/` — nomeado `Graduacao_Inscricoes_DD_MM_YYYY.xlsx`
2. No sidebar do dashboard, seleciona **"Upload real file"** e faz o upload
3. Todos os arquivos reais estão no `.gitignore` — nunca saem da sua máquina

---

### Decisões de design

- **Curvas acumuladas** em vez de deltas diários — mais útil para decisões de ritmo de campanha
- **Progresso como % da meta** (não absoluto) — permite comparação entre cursos de tamanhos diferentes
- **Pipeline por status** distingue leads inscritos vs. em processo vs. desistentes
- **Dados sintéticos incluídos** — o projeto roda completamente sem dados reais

---

*Built by [Lana](https://linkedin.com/in/YOUR_PROFILE) · Data Analyst · Growth Analytics*
