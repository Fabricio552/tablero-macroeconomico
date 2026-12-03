# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **2026-12-03 21:05 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Brasil:** `USD/UYU` cerró en **41.11** (+0.48% 1D | +5.30% YTD | pos. 52S: 100%) y el cruce bilateral **BRL/UYU** en **7.54** (+1.04% YTD), frente a un dólar global (**DXY**) en **+6.91% YTD**.
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.72% YTD** vs. **+5.30% YTD** del `USD/UYU` (brecha real **+0.58 p.p.**, dólar por encima de la inflación medida en UI).
- **Drivers globales (financiamiento y energía):** Tasa US 10Y en **5.08%** (+91.3 bps YTD) • WTI en **$84.19** (+46.62% YTD) • Oro en **$3766.2** (-13.24% YTD).
- **Alertas activas (10):** USD/UYU en máximo anual (100% del rango 52S); USD/ARS en máximo anual (100% del rango 52S); DXY en máximo anual (100% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (100% del rango 52S):** Cierre en 41.11 (+5.30% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1617.25 (+11.42% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (100% del rango 52S):** Cierre en 105.07 (+6.91% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Movimiento diario atípico en USD/UYU (+0.48%):** Desvío de +2.2σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*
- **[MEDIUM] Movimiento diario atípico en USD/BRL (+1.42%):** Desvío de +1.1σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D    | YTD       | 1A         | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:----------|:----------|:-----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.11   | +0.48%   | +1.02%    | +5.30%    | +5.15%     | 3.1%      | +2.2σ        | 37.45 – 41.11 (100%)     |
| USD/BRL      | BRL           |    5.67   | +1.42%   | -2.60%    | +3.54%    | +6.46%     | 19.0%     | +1.1σ        | 4.91 – 5.95 (73%)        |
| BRL/UYU      | UYU/BRL       |    7.54   | +0.47%   | +2.50%    | +1.04%    | -0.45%     | 22.7%     | +0.5σ        | 7.19 – 8.38 (30%)        |
| USD/ARS      | ARS (Oficial) | 1617.25   | +0.03%   | +0.89%    | +11.42%   | +11.04%    | 15.4%     | -0.2σ        | 1354.73 – 1617.25 (100%) |
| UI (BCU)     | UYU/UI        |    6.7264 | +0.02%   | +0.14%    | +4.72%    | +4.87%     | 0.3%      | n/a          | 6.41 – 6.73 (100%)       |
| DXY          | Índice        |  105.07   | +0.22%   | +1.35%    | +6.91%    | +6.29%     | 5.5%      | +0.2σ        | 96.22 – 105.07 (100%)    |
| WTI Oil      | USD/bbl       |   84.19   | -3.22%   | +0.61%    | +46.62%   | +42.82%    | 38.5%     | -1.3σ        | 55.27 – 112.95 (50%)     |
| Gold         | USD/oz        | 3766.2    | +2.36%   | +6.52%    | -13.24%   | -11.02%    | 33.6%     | +1.4σ        | 3515.40 – 5318.40 (14%)  |
| US 10Y Yield | % anual       |    5.08   | -0.0 bps | +22.8 bps | +91.3 bps | +101.9 bps | 6.4 bps/d | -0.1σ        | 3.96 – 5.31 (83%)        |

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
