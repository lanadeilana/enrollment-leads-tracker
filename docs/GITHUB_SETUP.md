# 🚀 Como subir no GitHub / How to push to GitHub

---

## Português — Passo a passo

### Pré-requisitos
- Git instalado → https://git-scm.com/downloads
- Conta no GitHub → https://github.com
- Python 3.10+ instalado

---

### Passo 1 — Criar o repositório no GitHub

1. Acessa github.com → clica em **"New repository"** (botão verde)
2. Nome sugerido: `enrollment-leads-tracker`
3. Deixa como **Public** (portfólio precisa ser visível)
4. **NÃO** marca "Add a README" — você já tem um
5. Clica em **"Create repository"**
6. Copia a URL que aparece (ex: `https://github.com/seu-usuario/enrollment-leads-tracker.git`)

---

### Passo 2 — Preparar a pasta localmente

Abre o terminal na pasta do projeto e roda:

```bash
# Entra na pasta
cd enrollment-leads-tracker

# Inicializa o git
git init

# Adiciona todos os arquivos
git add .

# Faz o primeiro commit
git commit -m "feat: initial enrollment leads tracker with Streamlit dashboard"
```

---

### Passo 3 — Conectar ao GitHub e subir

```bash
# Conecta ao repositório remoto (cole a URL do passo 1)
git remote add origin https://github.com/SEU_USUARIO/enrollment-leads-tracker.git

# Renomeia a branch principal
git branch -M main

# Sobe pro GitHub
git push -u origin main
```

Abre o GitHub — seu repositório vai estar lá com todos os arquivos. ✅

---

### Passo 4 — Gerar e commitar os dados sintéticos

```bash
# Gera o arquivo de dados sintéticos
python data/generate_synthetic.py

# Adiciona e sobe
git add data/sample/base_diaria_SYNTHETIC.xlsx
git commit -m "data: add synthetic sample data for demo"
git push
```

---

### Passo 5 — Testar o dashboard localmente

```bash
# Instala dependências
pip install -r requirements.txt

# Roda o dashboard
streamlit run app/dashboard.py
```

Vai abrir no navegador em `http://localhost:8501` 🎉

---

### Passo 6 — Deploy no Streamlit Cloud (opcional mas impactante pra portfólio)

1. Acessa https://share.streamlit.io
2. Loga com sua conta GitHub
3. Clica em **"New app"**
4. Seleciona: repositório `enrollment-leads-tracker`, branch `main`, file `app/dashboard.py`
5. Clica em **"Deploy"**

Em ~2 minutos você tem um link público do tipo:
`https://seu-usuario-enrollment-leads-tracker.streamlit.app`

Esse link vai direto no README e no LinkedIn. 💪

---

### Fluxo de uso diário (Insper)

Para usar no dia a dia com dados reais:

```bash
# 1. Baixa a base bruta do CRM e salva em:
data/raw/Graduacao_Inscricoes_DD_MM_YYYY.xlsx

# 2. Roda o pipeline
python pipeline/update_leads.py

# 3. Abre o dashboard
streamlit run app/dashboard.py
# → No sidebar, seleciona "Upload real file" e faz upload da base do dia
```

Os dados reais ficam só na sua máquina — o `.gitignore` garante que nunca sobem pro GitHub.

---

### Atualizar o repositório depois de mudanças

```bash
git add .
git commit -m "descricao do que mudou"
git push
```

---

## English — Step by step

### Prerequisites
- Git installed → https://git-scm.com/downloads
- GitHub account → https://github.com
- Python 3.10+

---

### Step 1 — Create the repo on GitHub

1. Go to github.com → click **"New repository"**
2. Suggested name: `enrollment-leads-tracker`
3. Set to **Public** (portfolio needs to be visible)
4. Do **NOT** check "Add a README" — you already have one
5. Click **"Create repository"**
6. Copy the URL shown (e.g. `https://github.com/your-username/enrollment-leads-tracker.git`)

---

### Step 2 — Initialize git locally

```bash
cd enrollment-leads-tracker
git init
git add .
git commit -m "feat: initial enrollment leads tracker with Streamlit dashboard"
```

---

### Step 3 — Connect and push

```bash
git remote add origin https://github.com/YOUR_USERNAME/enrollment-leads-tracker.git
git branch -M main
git push -u origin main
```

---

### Step 4 — Add synthetic data

```bash
python data/generate_synthetic.py
git add data/sample/base_diaria_SYNTHETIC.xlsx
git commit -m "data: add synthetic sample data for demo"
git push
```

---

### Step 5 — Run locally

```bash
pip install -r requirements.txt
streamlit run app/dashboard.py
```

Opens at `http://localhost:8501` 🎉

---

### Step 6 — Deploy on Streamlit Cloud (recommended for portfolio)

1. Go to https://share.streamlit.io
2. Log in with GitHub
3. Click **"New app"** → select your repo, branch `main`, file `app/dashboard.py`
4. Click **"Deploy"**

You'll get a public URL in ~2 minutes. Put it in your README and LinkedIn. 💪
