# 🌎 Monitor Macroeconómico & Riesgo Cambiario V3 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`, incluida **Soja en USD/t**), datos oficiales del **Banco Central del Uruguay (USD/UYU, BRL/UYU, UI y UR)** y **dólar financiero argentino (MEP / Blue)**, con detección de anomalías (`Z-Score`), alertas por precio objetivo, histórico en CSV, vista **Imprimir / PDF** y un **simulador interactivo de márgenes y caja** con evolución histórica de 12 meses.

*Última actualización automática: **2026-12-21 21:37 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o visitá GitHub Pages).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Región:** `USD/UYU` cerró en **41.41** (-0.27% 1D | +6.08% YTD | pos. 52S: 91%) y el cruce bilateral **BRL/UYU** en **7.6** (+1.80% YTD), frente a un dólar global (**DXY**) en **+8.05% YTD** (Argentina MEP **1661**, brecha **+2.1%** vs. oficial).
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.92% YTD** vs. **+6.08% YTD** del `USD/UYU` (brecha real **+1.16 p.p.**, dólar por encima de la inflación medida en UI) · `UR (BCU)` en **1951.01** (+5.94% YTD).
- **Drivers globales (tasas y commodities):** Tasa US 10Y en **5.01%** (+84.7 bps YTD) • WTI en **$81.79** (+42.44% YTD) • Oro en **$3635.9** (-16.24% YTD) • Soja en **$475.0/t** (+25.45% YTD).
- **Alertas activas (4):** USD/ARS en máximo anual (100% del rango 52S); Presión semanal acumulada en USD/ARS (+2.54% en 5D); Presión semanal acumulada en WTI Oil (+5.51% en 5D).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1627.0 (+12.09% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Presión semanal acumulada en USD/ARS (+2.54% en 5D):** Volatilidad 20D actual: 20.4%. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*
- **[MEDIUM] Presión semanal acumulada en WTI Oil (+5.51% en 5D):** Volatilidad 20D actual: 38.6%. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*
- **[MEDIUM] Presión semanal acumulada en US 10Y Yield (+15.1 bps en 5D):** Volatilidad 20D actual: 5.1 bps/d. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D    | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:----------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.41   | -0.27%   | -0.37%    | +6.08%    | +6.00%    | 4.9%      | -1.2σ        | 37.45 – 41.81 (91%)      |
| USD/BRL      | BRL           |    5.64   | -0.34%   | -1.73%    | +3.07%    | +1.89%    | 17.0%     | -0.1σ        | 4.91 – 5.95 (71%)        |
| BRL/UYU      | UYU/BRL       |    7.6    | +0.11%   | +0.56%    | +1.80%    | +1.14%    | 20.1%     | +0.0σ        | 7.19 – 8.38 (34%)        |
| USD/ARS      | ARS (Oficial) | 1627      | +0.46%   | +2.54%    | +12.09%   | +12.27%   | 20.4%     | +0.2σ        | 1354.73 – 1628.49 (99%)  |
| USD/ARS MEP  | ARS (MEP)     | 1661.3    | +0.00%   | -0.25%    | +10.64%   | +10.64%   | 14.1%     | +0.3σ        | 1396.50 – 1743.10 (76%)  |
| USD/ARS Blue | ARS (Blue)    | 1690      | +0.00%   | +0.60%    | +10.46%   | +12.29%   | 10.5%     | -0.1σ        | 1390.00 – 1710.00 (94%)  |
| UI (BCU)     | UYU/UI        |    6.7395 | +0.03%   | +0.07%    | +4.92%    | +4.96%    | 0.2%      | n/a          | 6.42 – 6.74 (100%)       |
| UR (BCU)     | UYU/UR        | 1951.01   | +0.00%   | +0.00%    | +5.94%    | +5.94%    | 0.4%      | n/a          | 1841.56 – 1951.01 (100%) |
| DXY          | Índice        |  106.19   | -0.09%   | +0.26%    | +8.05%    | +8.04%    | 6.1%      | -0.5σ        | 96.22 – 106.62 (96%)     |
| WTI Oil      | USD/bbl       |   81.79   | +0.66%   | +5.51%    | +42.44%   | +40.99%   | 38.6%     | +0.3σ        | 55.99 – 112.95 (45%)     |
| Gold         | USD/oz        | 3635.9    | -1.14%   | -1.46%    | -16.24%   | -18.65%   | 25.4%     | -0.8σ        | 3515.40 – 5318.40 (7%)   |
| Soja         | USD/t         |  475      | +1.69%   | +3.09%    | +25.45%   | +22.74%   | 13.2%     | +1.9σ        | 375.98 – 487.96 (88%)    |
| US 10Y Yield | % anual       |    5.01   | +3.1 bps | +15.1 bps | +84.7 bps | +84.1 bps | 5.1 bps/d | +0.6σ        | 3.96 – 5.31 (78%)        |

## 📈 Tablero Ejecutivo (4 Vistas)
![Dashboard Macro](./output/macro_dashboard.png)

---

## ⚙️ Arquitectura Modular (V3)

```text
Yahoo Finance (yfinance, Soja USD/t) + BCU vía datosUruguay.com (USD, BRL, UI, UR) + ArgentinaDatos (MEP/Blue)
        │
        ▼
  src/extract.py        ──▶ Descarga + filtro días hábiles UY (UTC-3) + enriquecimiento local
        │
        ▼
  src/analyze.py        ──▶ % / bps, Vol 20D, Z-Score, Alertas (estadísticas + objetivos), Brief y CSV histórico
        │
        ├──▶ src/charts_static.py  ──▶ output/macro_dashboard.png (4 vistas estáticas)
        ├──▶ src/dashboard_web.py  ──▶ docs/index.html (3 pestañas, Simulador 12M, localStorage, PDF, CSV Excel UY)
        ├──▶ src/notify.py         ──▶ Email HTML (con Cierre Semanal los viernes), WhatsApp, Slack y Telegram
        └──▶ src/report.py         ──▶ Orquestador principal + README.md
        ▲
GitHub Actions (.github/workflows/update_macro.yml — workflow_dispatch puntual Lun–Vie ~18:30 UY vía Google Apps Script)
```

## 📐 Criterios Metodológicos
- **Días hábiles y corte horario UY (`UTC-3`):** excluye sábados, domingos y cierres parciales del día UTC siguiente para evitar falsas variaciones `+0.00% 1D`.
- **Tasas vs. Precios:** `US 10Y Yield` (`^TNX`) reporta variaciones en **puntos básicos (`bps`)**; monedas, índices y commodities reportan variaciones porcentuales (`%`). **Soja (`ZS=F`)** se convierte de centavos/bushel a **USD/tonelada (`× 0.367437`)**.
- **Competitividad Regional & Costos Locales:** incorpora `BRL/UYU`, **UI (BCU)**, **UR (BCU)** y **USD/ARS MEP / Blue** junto con la serie activable `TCR Real (USD ÷ UI)`.
- **Volatilidad y Anomalías (`Z-Score 1D`):** mide la desviación estándar anualizada de 20 días hábiles y marca movimientos diarios atípicos (`|Z| ≥ 2.0σ`) o rupturas de **Rango 52S**.
- **Correlaciones (60 días hábiles):** calculadas sobre cambios diarios observados de activos de mercado (`pct_change()` en precios, `diff()` en tasas), excluyendo `UI (BCU)` y `UR (BCU)`.
- **Fuentes y Atribución:** **market**: Yahoo Finance (yfinance) | **usd_uyu**: BCU oficial (vía datosUruguay.com) | **brl_uyu**: BCU oficial (vía datosUruguay.com) | **ui_bcu**: BCU oficial (vía datosUruguay.com) | **ur_bcu**: BCU oficial (vía datosUruguay.com) | **ar_fx**: ArgentinaDatos / DolarAPI (MEP, Blue). Datos oficiales del BCU consumidos vía [datosUruguay.com](https://datosuruguay.com) bajo licencia CC-BY-4.0; cotizaciones MEP/Blue vía ArgentinaDatos/DolarAPI.

## 🔔 Notificaciones Automáticas y Alertas Objetivo

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
pytest
python src/report.py
```

Para activar envíos automáticos en GitHub Actions (**Settings → Secrets and variables → Actions**):

- **Email diario ejecutivo al cierre (Lun–Vie con tabla, alertas, Morning Brief, gráfico adjunto y link al tablero — los viernes incluye edición automática de Cierre Semanal):**
  - *Gmail (2 pasos):* `EMAIL_FROM` (tu correo Gmail) y `EMAIL_PASSWORD` (**Contraseña de aplicación** de Google de 16 caracteres).
  - *Opcionales:* `EMAIL_TO` (si se omite, se envía al mismo `EMAIL_FROM`; admite varios correos separados por coma), `EMAIL_SMTP_HOST` (por defecto `smtp.gmail.com`), `EMAIL_SMTP_PORT` (por defecto `465` SSL; admite `587` STARTTLS) y `DASHBOARD_URL`.
- **Alertas por precio objetivo del negocio (Variable o Secret `CUSTOM_ALERT_RULES`):**
  - Definí tus propios umbrales separados por `;` (admite coma o punto decimal y etiqueta opcional con `|`), por ejemplo: `USD/UYU >= 42,00 | Revisar lista de precios; BRL/UYU <= 7,30 | Evaluar stock Brasil`. Se muestran con prioridad máxima en el tablero y en el correo.
- **WhatsApp diario al cierre (opcional):**
  - *CallMeBot:* `CALLMEBOT_PHONE` y `CALLMEBOT_APIKEY`.
  - *Twilio WhatsApp:* `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_TO` y opcional `TWILIO_WHATSAPP_FROM`.
  - *Webhook externo (Evolution API / Make / n8n):* `WHATSAPP_WEBHOOK_URL` y opcionales `WHATSAPP_WEBHOOK_TOKEN` / `WHATSAPP_WEBHOOK_TO`.
- **Slack / Telegram (solo cuando saltan alertas `HIGH`/`MEDIUM`):** `SLACK_WEBHOOK_URL` o `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`.

---
*Desarrollado con Python (`yfinance`, `pandas`, `requests`, `matplotlib`, `seaborn`, `plotly`, `pytest`) y automatizado con GitHub Actions.*
