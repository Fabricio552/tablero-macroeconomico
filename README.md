# 🌎 Monitor Macroeconómico & Riesgo Cambiario V3 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`, incluida **Soja en USD/t**), datos oficiales del **Banco Central del Uruguay (USD/UYU, BRL/UYU, UI y UR)** y **dólar financiero argentino (MEP / Blue)**, con detección de anomalías (`Z-Score`), alertas por precio objetivo, histórico en CSV, vista **Imprimir / PDF** y un **simulador interactivo de márgenes y caja** con evolución histórica de 12 meses.

*Última actualización automática: **2026-12-28 21:37 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o visitá GitHub Pages).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Región:** `USD/UYU` cerró en **41.35** (+0.13% 1D | +5.92% YTD | pos. 52S: 90%) y el cruce bilateral **BRL/UYU** en **7.64** (+2.40% YTD), frente a un dólar global (**DXY**) en **+8.28% YTD** (Argentina MEP **1665**, brecha **+2.2%** vs. oficial).
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.99% YTD** vs. **+5.92% YTD** del `USD/UYU` (brecha real **+0.93 p.p.**, dólar por encima de la inflación medida en UI) · `UR (BCU)` en **1951.01** (+5.94% YTD).
- **Drivers globales (tasas y commodities):** Tasa US 10Y en **5.04%** (+87.3 bps YTD) • WTI en **$80.18** (+39.64% YTD) • Oro en **$3607.5** (-16.90% YTD) • Soja en **$460.95/t** (+21.74% YTD).
- **Alertas activas (3):** USD/ARS en máximo anual (100% del rango 52S); USD/ARS Blue en máximo anual (98% del rango 52S); DXY en máximo anual (98% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1629.0 (+12.23% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS Blue en máximo anual (98% del rango 52S):** Cierre en 1705.0 (+11.44% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (98% del rango 52S):** Cierre en 106.42 (+8.28% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D   | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:---------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.35   | +0.13%   | -0.41%   | +5.92%    | +5.66%    | 4.9%      | +0.2σ        | 37.45 – 41.81 (90%)      |
| USD/BRL      | BRL           |    5.68   | +0.63%   | +0.29%   | +3.73%    | +2.49%    | 13.2%     | +0.7σ        | 4.91 – 5.95 (74%)        |
| BRL/UYU      | UYU/BRL       |    7.64   | -0.05%   | +0.70%   | +2.40%    | +1.57%    | 13.3%     | -0.2σ        | 7.19 – 8.38 (38%)        |
| USD/ARS      | ARS (Oficial) | 1629      | -0.09%   | +0.59%   | +12.23%   | +12.31%   | 24.9%     | -0.1σ        | 1354.73 – 1630.50 (99%)  |
| USD/ARS MEP  | ARS (MEP)     | 1664.79   | +0.00%   | +0.21%   | +10.88%   | +10.88%   | 9.9%      | +0.0σ        | 1396.50 – 1743.10 (77%)  |
| USD/ARS Blue | ARS (Blue)    | 1705      | +0.00%   | +0.89%   | +11.44%   | +11.44%   | 8.8%      | +0.0σ        | 1390.00 – 1710.00 (98%)  |
| UI (BCU)     | UYU/UI        |    6.7441 | +0.04%   | +0.10%   | +4.99%    | +5.00%    | 0.2%      | n/a          | 6.42 – 6.74 (100%)       |
| UR (BCU)     | UYU/UR        | 1951.01   | +0.00%   | +0.00%   | +5.94%    | +5.94%    | 0.4%      | n/a          | 1841.56 – 1951.01 (100%) |
| DXY          | Índice        |  106.42   | +0.34%   | +0.12%   | +8.28%    | +8.54%    | 5.9%      | +0.6σ        | 96.22 – 106.62 (98%)     |
| WTI Oil      | USD/bbl       |   80.18   | -0.93%   | -1.32%   | +39.64%   | +38.05%   | 40.8%     | -0.3σ        | 55.99 – 112.95 (42%)     |
| Gold         | USD/oz        | 3607.5    | -1.07%   | -1.91%   | -16.90%   | -16.95%   | 21.9%     | -0.8σ        | 3515.40 – 5318.40 (5%)   |
| Soja         | USD/t         |  460.95   | -1.92%   | -1.32%   | +21.74%   | +19.53%   | 16.9%     | -2.0σ        | 375.98 – 487.96 (76%)    |
| US 10Y Yield | % anual       |    5.04   | +0.8 bps | +5.7 bps | +87.3 bps | +92.0 bps | 4.5 bps/d | -0.0σ        | 3.96 – 5.31 (80%)        |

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
