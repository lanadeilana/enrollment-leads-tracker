import pandas as pd
import numpy as np
from datetime import date, timedelta
import random

random.seed(42)
np.random.seed(42)

CURSOS = [
    'ADMINISTRAÇÃO',
    'CIÊNCIAS ECONÔMICAS',
    'DIREITO',
    'CIÊNCIA DA COMPUTAÇÃO',
    'ENGENHARIA DE COMPUTAÇÃO',
    'ENGENHARIA DE PRODUÇÃO',
    'ENGENHARIA MECATRÔNICA',
    'ENGENHARIA MECÂNICA',
]

STATUS_OPTIONS = [
    'Preenchimento completo',
    'Preenchimento Completo Pendente Bolsa',
    'Incompleto',
    'Aguardando confirmação de pagamento',
    'Inscrição Confirmada',
    'Inscrição Confirmada Pendente Bolsa',
    'Desistente',
    'Inativo',
]

STATUS_WEIGHTS = [0.25, 0.05, 0.20, 0.05, 0.28, 0.07, 0.05, 0.05]

CURSO_VOLUME = {
    'ADMINISTRAÇÃO': 2200,
    'CIÊNCIAS ECONÔMICAS': 1700,
    'DIREITO': 850,
    'CIÊNCIA DA COMPUTAÇÃO': 580,
    'ENGENHARIA DE COMPUTAÇÃO': 420,
    'ENGENHARIA DE PRODUÇÃO': 360,
    'ENGENHARIA MECATRÔNICA': 220,
    'ENGENHARIA MECÂNICA': 250,
}

CAMP_START = date(2026, 3, 2)
CAMP_END   = date(2026, 7, 17)
total_days = (CAMP_END - CAMP_START).days

rows = []
cpf_counter = 10000000000

for curso, total in CURSO_VOLUME.items():
    for i in range(total):
        # distribute registrations with a realistic curve (heavier early)
        day_offset = int(np.random.beta(1.5, 4) * total_days)
        reg_date = CAMP_START + timedelta(days=day_offset)
        
        treineiro = 'Sim' if random.random() < 0.25 else 'Nao'
        status = random.choices(STATUS_OPTIONS, weights=STATUS_WEIGHTS)[0]
        
        cpf = str(cpf_counter).zfill(11)
        cpf_counter += random.randint(1, 5)
        
        rows.append({
            'CPF': cpf,
            'Data Inscricao': reg_date,
            'Curso Nome': curso,
            'Treineiro': treineiro,
            'Status': status,
        })

df = pd.DataFrame(rows)
df = df.sort_values('Data Inscricao').reset_index(drop=True)

# Add some duplicate CPFs (same person, multiple courses) - realistic
n_duplicates = 300
for _ in range(n_duplicates):
    original = df.sample(1).iloc[0]
    new_curso = random.choice([c for c in CURSOS if c != original['Curso Nome']])
    row = original.copy()
    row['Curso Nome'] = new_curso
    row['Data Inscricao'] = original['Data Inscricao'] + timedelta(days=random.randint(1, 10))
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

df = df.sort_values('Data Inscricao').reset_index(drop=True)

print(f"Total rows: {len(df)}")
print(f"Date range: {df['Data Inscricao'].min()} to {df['Data Inscricao'].max()}")
print("\nStatus distribution:")
print(df['Status'].value_counts())
print("\nCurso distribution:")
print(df['Curso Nome'].value_counts())

# Save with same structure as original (skiprows=4 means 4 header rows)
output_path = '/home/claude/base_diaria_2026_SYNTHETIC.xlsx'

# Create with extra header rows to match original format
with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
    # Write 4 blank rows then data (to match skiprows=4)
    empty = pd.DataFrame([[''] * len(df.columns)] * 4, columns=df.columns)
    combined = pd.concat([empty, df], ignore_index=True)
    combined.to_excel(writer, sheet_name='Graduacao_Inscricoes', index=False)

print(f"\nSaved to {output_path}")
