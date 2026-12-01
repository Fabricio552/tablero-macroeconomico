# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **2026-12-01 10:04 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Brasil:** `USD/UYU` cerró en **40.78** (+0.00% 1D | +4.46% YTD | pos. 52S: 100%) y el cruce bilateral **BRL/UYU** en **7.53** (+0.80% YTD), frente a un dólar global (**DXY**) en **+6.02% YTD**.
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.68% YTD** vs. **+4.46% YTD** del `USD/UYU` (brecha real **-0.22 p.p.**, dólar por debajo de la UI (atraso cambiario real)).
- **Drivers globales (financiamiento y energía):** Tasa US 10Y en **4.92%** (+76.0 bps YTD) • WTI en **$83.25** (+44.98% YTD) • Oro en **$3673.6** (-15.38% YTD).
- **Alertas activas (4):** USD/UYU en máximo anual (100% del rango 52S); USD/ARS en máximo anual (100% del rango 52S); Movimiento diario atípico en USD/ARS (+3.15%).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (100% del rango 52S):** Cierre en 40.78 (+4.46% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1609.5 (+10.89% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] Movimiento diario atípico en USD/ARS (+3.15%):** Desvío de +4.4σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*
- **[MEDIUM] Presión semanal acumulada en USD/BRL (-6.32% en 5D):** Volatilidad 20D actual: 18.8%. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D   | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:---------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   40.78   | +0.00%   | +0.21%   | +4.46%    | +4.16%    | 2.7%      | -0.4σ        | 37.45 – 40.78 (100%)     |
| USD/BRL      | BRL           |    5.55   | -0.07%   | -6.32%   | +1.41%    | +3.69%    | 18.8%     | -0.2σ        | 4.91 – 5.95 (62%)        |
| BRL/UYU      | UYU/BRL       |    7.53   | +0.00%   | +2.26%   | +0.80%    | -0.45%    | 20.6%     | +0.2σ        | 7.19 – 8.38 (28%)        |
| USD/ARS      | ARS (Oficial) | 1609.5    | +3.15%   | +1.87%   | +10.89%   | +10.90%   | 15.4%     | +4.4σ        | 1354.73 – 1609.50 (100%) |
| UI (BCU)     | UYU/UI        |    6.7238 | +0.02%   | +0.14%   | +4.68%    | +4.84%    | 0.3%      | n/a          | 6.41 – 6.72 (100%)       |
| DXY          | Índice        |  104.19   | -0.19%   | +0.37%   | +6.02%    | +4.86%    | 5.9%      | -0.9σ        | 96.22 – 104.39 (98%)     |
| WTI Oil      | USD/bbl       |   83.25   | +1.03%   | +1.46%   | +44.98%   | +41.97%   | 44.3%     | +0.6σ        | 55.27 – 112.95 (49%)     |
| Gold         | USD/oz        | 3673.6    | +0.21%   | +3.14%   | -15.38%   | -12.96%   | 34.6%     | +0.3σ        | 3515.40 – 5318.40 (9%)   |
| US 10Y Yield | % anual       |    4.92   | +0.0 bps | +1.9 bps | +76.0 bps | +83.7 bps | 6.0 bps/d | -0.0σ        | 3.96 – 5.31 (71%)        |

## 📈 Tablero Ejecutivo (4 Vistas)
![Dashboard Macro](./output/macro_dashboard.png)

---

## ⚙️ Arquitectura V2

```text
Yahoo Finance (yfinance) + BCU vía datosUruguay.com (UI y BRL/UYU)
        │
        ▼
  src/extract.py   ──▶ Descarga + enriquecimiento local (fallback automático)
        │
        ▼
  src/analyze.py   ──▶ % / bps, Vol 20D, Z-Score, Alertas, Brief y data/macro_history.csv
        │
        ▼
  src/report.py    ──▶ output/macro_dashboard.png + docs/index.html (Simulador) + README.md
        │              (+ notificaciones automáticas Email / WhatsApp / Slack / Telegram en CI)
        ▲
GitHub Actions (.github/workflows/update_macro.yml — Lun–Vie 21:30 UTC)
```

## 📐 Criterios Metodológicos
- **Tasas vs. Precios:** `US 10Y Yield` (`^TNX`) reporta variaciones en **puntos básicos (`bps`)**; monedas, índices y commodities reportan variaciones porcentuales (`%`).
- **Competitividad Bilateral & Costos Locales:** incorpora `BRL/UYU` (pesos uruguayos por 1 real) y la **Unidad Indexada (`UI BCU`)** para medir brecha real entre dólar e inflación local indexada.
- **Volatilidad y Anomalías (`Z-Score 1D`):** mide la desviación estándar anualizada de 20 días hábiles y marca movimientos diarios atípicos (`|Z| ≥ 2.0σ`) o rupturas de **Rango 52S**.
- **Correlaciones (60 días hábiles):** calculadas sobre cambios diarios observados de activos de mercado (`pct_change()` en precios, `diff()` en tasas), excluyendo `UI (BCU)` por ser una interpolación diaria de inflación pasada.
- **Fuentes y Atribución:** **market**: Yahoo Finance (yfinance) | **usd_uyu**: BCU oficial (vía datosUruguay.com) | **brl_uyu**: BCU oficial (vía datosUruguay.com) | **ui_bcu**: BCU oficial (vía datosUruguay.com). Datos oficiales del BCU consumidos vía [datosUruguay.com](https://datosuruguay.com) bajo licencia CC-BY-4.0; `USD/ARS` (`ARS=X`) refleja tipo de cambio oficial mayorista.

## 🔔 Notificaciones Automáticas (Email, WhatsApp, Slack y Telegram)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
pytest
python src/report.py
```

Para activar envíos automáticos en GitHub Actions (**Settings → Secrets and variables → Actions**):

- **Email diario ejecutivo al cierre (Lun–Vie con tabla, alertas, Morning Brief, gráfico adjunto y link al tablero — Recomendado):**
  - *Gmail (2 pasos):* `EMAIL_FROM` (tu correo Gmail) y `EMAIL_PASSWORD` (**Contraseña de aplicación** de Google de 16 caracteres).
  - *Opcionales:* `EMAIL_TO` (si se omite, se envía al mismo `EMAIL_FROM`; admite varios correos separados por coma), `EMAIL_SMTP_HOST` (por defecto `smtp.gmail.com`), `EMAIL_SMTP_PORT` (por defecto `465` SSL; admite `587` STARTTLS) y `DASHBOARD_URL`.
- **WhatsApp diario al cierre (opcional):**
  - *CallMeBot:* `CALLMEBOT_PHONE` y `CALLMEBOT_APIKEY`.
  - *Twilio WhatsApp:* `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_TO` y opcional `TWILIO_WHATSAPP_FROM`.
  - *Webhook externo (Evolution API / Make / n8n):* `WHATSAPP_WEBHOOK_URL` y opcionales `WHATSAPP_WEBHOOK_TOKEN` / `WHATSAPP_WEBHOOK_TO`.
- **Slack / Telegram (solo cuando saltan alertas `HIGH`/`MEDIUM`):** `SLACK_WEBHOOK_URL` o `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`.

---
*Desarrollado con Python (`yfinance`, `pandas`, `requests`, `matplotlib`, `seaborn`, `plotly`, `pytest`) y automatizado con GitHub Actions.*
