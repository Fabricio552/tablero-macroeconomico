# 🌎 Monitor Macroeconómico & Riesgo Cambiario V3 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`, incluida **Soja en USD/t**), datos oficiales del **Banco Central del Uruguay (USD/UYU, BRL/UYU, UI y UR)** y **dólar financiero argentino (MEP / Blue)**, con detección de anomalías (`Z-Score`), alertas por precio objetivo, histórico en CSV, vista **Imprimir / PDF** y un **simulador interactivo de márgenes y caja** con evolución histórica de 12 meses.

*Última actualización automática: **2026-12-31 21:37 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o visitá GitHub Pages).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Región:** `USD/UYU` cerró en **41.34** (+0.00% 1D | +6.32% YTD | pos. 52S: 89%) y el cruce bilateral **BRL/UYU** en **7.7** (+1.96% YTD), frente a un dólar global (**DXY**) en **+9.21% YTD** (Argentina MEP **1668**, brecha **+2.4%** vs. oficial).
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+5.01% YTD** vs. **+6.32% YTD** del `USD/UYU` (brecha real **+1.31 p.p.**, dólar por encima de la inflación medida en UI) · `UR (BCU)` en **1951.01** (+5.58% YTD).
- **Drivers globales (tasas y commodities):** Tasa US 10Y en **5.20%** (+101.3 bps YTD) • WTI en **$80.63** (+40.67% YTD) • Oro en **$3584.8** (-17.20% YTD) • Soja en **$466.19/t** (+23.24% YTD).
- **Alertas activas (6):** USD/ARS en máximo anual (99% del rango 52S); USD/ARS Blue en máximo anual (98% del rango 52S); DXY en máximo anual (100% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/ARS en máximo anual (99% del rango 52S):** Cierre en 1628.0 (+12.29% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS Blue en máximo anual (98% del rango 52S):** Cierre en 1715.0 (+12.09% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (100% del rango 52S):** Cierre en 107.49 (+9.21% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] Movimiento diario atípico en WTI Oil (+5.59%):** Desvío de +2.6σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*
- **[HIGH] Movimiento diario atípico en US 10Y Yield (+14.4 bps):** Desvío de +4.2σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |   Último | Var 1D    | Var 5D    | YTD        | 1A         | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|---------:|:----------|:----------|:-----------|:-----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.34  | +0.00%    | -0.05%    | +6.32%     | +6.32%     | 4.9%      | -0.2σ        | 37.45 – 41.81 (89%)      |
| USD/BRL      | BRL           |    5.72  | +0.76%    | +1.03%    | +3.61%     | +3.61%     | 11.8%     | +0.9σ        | 4.91 – 5.95 (78%)        |
| BRL/UYU      | UYU/BRL       |    7.7   | +0.00%    | +1.44%    | +1.96%     | +1.96%     | 9.3%      | -0.3σ        | 7.19 – 8.38 (43%)        |
| USD/ARS      | ARS (Oficial) | 1628     | -0.09%    | +0.03%    | +12.29%    | +12.29%    | 20.0%     | -0.1σ        | 1354.73 – 1630.50 (99%)  |
| USD/ARS MEP  | ARS (MEP)     | 1667.5   | +0.00%    | +0.26%    | +10.59%    | +10.59%    | 10.0%     | -0.1σ        | 1396.50 – 1743.10 (78%)  |
| USD/ARS Blue | ARS (Blue)    | 1715     | +0.00%    | +0.59%    | +12.09%    | +12.09%    | 8.2%      | -0.3σ        | 1390.00 – 1720.00 (98%)  |
| UI (BCU)     | UYU/UI        |    6.746 | +0.01%    | +0.08%    | +5.01%     | +5.01%     | 0.2%      | n/a          | 6.42 – 6.75 (100%)       |
| UR (BCU)     | UYU/UR        | 1951.01  | +0.00%    | +0.00%    | +5.58%     | +5.58%     | 0.0%      | n/a          | 1847.96 – 1951.01 (100%) |
| DXY          | Índice        |  107.49  | +0.46%    | +1.05%    | +9.21%     | +9.21%     | 6.0%      | +0.9σ        | 96.22 – 107.49 (100%)    |
| WTI Oil      | USD/bbl       |   80.63  | +5.59%    | -0.81%    | +40.67%    | +40.67%    | 43.5%     | +2.6σ        | 55.99 – 112.95 (43%)     |
| Gold         | USD/oz        | 3584.8   | +1.45%    | -0.93%    | -17.20%    | -17.20%    | 22.0%     | +1.1σ        | 3515.40 – 5318.40 (4%)   |
| Soja         | USD/t         |  466.19  | +0.20%    | -1.25%    | +23.24%    | +23.24%    | 16.5%     | +0.2σ        | 375.98 – 487.96 (81%)    |
| US 10Y Yield | % anual       |    5.2   | +14.4 bps | +17.2 bps | +101.3 bps | +101.3 bps | 4.7 bps/d | +4.2σ        | 3.96 – 5.31 (92%)        |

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
