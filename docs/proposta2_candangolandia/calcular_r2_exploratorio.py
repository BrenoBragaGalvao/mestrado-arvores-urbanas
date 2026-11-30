"""R² descritivo, sem reajuste. Fonte: TABELA_10_ARVORES_CHMV2_MAX5M_CAMPO.csv, pacote de reprodução da Proposta 2, 28/11/2026."""
import csv
from pathlib import Path
from statistics import mean
from math import sqrt
rows = list(csv.DictReader(Path(__file__).with_name("r2_exploratorio_10_can.csv").open(encoding="utf-8")))
y = [float(r["campo_m"]) for r in rows]
sst = sum((v-mean(y))**2 for v in y)
for col in ("chmv2_historico_m", "chmv2_max5m_m", "eth2020_m"):
    e = [float(r[col])-v for r,v in zip(rows,y)]
    sse = sum(v*v for v in e)
    print(col, "n",len(y),"MAE",mean(map(abs,e)),"RMSE",sqrt(mean(v*v for v in e)),"vies",mean(e),"R2",1-sse/sst)
