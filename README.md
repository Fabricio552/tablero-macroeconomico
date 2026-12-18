# 🌎 Monitor Macroeconómico & Riesgo Cambiario V3 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`, incluida **Soja en USD/t**), datos oficiales del **Banco Central del Uruguay (USD/UYU, BRL/UYU, UI y UR)** y **dólar financiero argentino (MEP / Blue)**, con detección de anomalías (`Z-Score`), alertas por precio objetivo, histórico en CSV, vista **Imprimir / PDF** y un **simulador interactivo de márgenes y caja** con evolución histórica de 12 meses.

*Última actualización automática: **2026-12-18 21:37 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o visitá GitHub Pages).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Región:** `USD/UYU` cerró en **41.52** (-0.12% 1D | +6.36% YTD | pos. 52S: 94%) y el cruce bilateral **BRL/UYU** en **7.59** (+1.69% YTD), frente a un dólar global (**DXY**) en **+8.30% YTD** (Argentina MEP **1678**, brecha **+3.4%** vs. oficial).
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.89% YTD** vs. **+6.36% YTD** del `USD/UYU` (brecha real **+1.47 p.p.**, dólar por encima de la inflación medida en UI) · `UR (BCU)` en **1951.01** (+5.94% YTD).
- **Drivers globales (tasas y commodities):** Tasa US 10Y en **4.98%** (+81.6 bps YTD) • WTI en **$80.94** (+40.96% YTD) • Oro en **$3669.1** (-15.48% YTD) • Soja en **$466.55/t** (+23.22% YTD).
- **Alertas activas (3):** USD/ARS en máximo anual (98% del rango 52S); DXY en máximo anual (98% del rango 52S); Movimiento diario atípico en USD/BRL (-1.43%).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/ARS en máximo anual (98% del rango 52S):** Cierre en 1624.0 (+11.89% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (98% del rango 52S):** Cierre en 106.44 (+8.30% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Movimiento diario atípico en USD/BRL (-1.43%):** Desvío de -1.3σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D   | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:---------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.52   | -0.12%   | +0.03%   | +6.36%    | +5.98%    | 4.8%      | -0.8σ        | 37.45 – 41.81 (94%)      |
| USD/BRL      | BRL           |    5.68   | -1.43%   | -1.68%   | +3.69%    | +2.89%    | 16.8%     | -1.3σ        | 4.91 – 5.95 (74%)        |
| BRL/UYU      | UYU/BRL       |    7.59   | +0.42%   | -0.52%   | +1.69%    | +1.52%    | 20.4%     | +0.3σ        | 7.19 – 8.38 (34%)        |
| USD/ARS      | ARS (Oficial) | 1624      | +0.32%   | -0.22%   | +11.89%   | +11.94%   | 20.4%     | +0.1σ        | 1354.73 – 1628.49 (98%)  |
| USD/ARS MEP  | ARS (MEP)     | 1678.5    | +0.00%   | +1.17%   | +11.79%   | +11.79%   | 13.8%     | -0.1σ        | 1396.50 – 1743.10 (81%)  |
| USD/ARS Blue | ARS (Blue)    | 1695      | +0.00%   | +1.50%   | +10.78%   | +13.76%   | 10.5%     | -0.2σ        | 1390.00 – 1710.00 (95%)  |
| UI (BCU)     | UYU/UI        |    6.7376 | +0.01%   | +0.07%   | +4.89%    | +4.95%    | 0.2%      | n/a          | 6.42 – 6.74 (100%)       |
| UR (BCU)     | UYU/UR        | 1951.01   | +0.00%   | +0.00%   | +5.94%    | +5.94%    | 0.4%      | n/a          | 1841.56 – 1951.01 (100%) |
| DXY          | Índice        |  106.44   | +0.37%   | +0.88%   | +8.30%    | +8.14%    | 6.3%      | +0.7σ        | 96.22 – 106.62 (98%)     |
| WTI Oil      | USD/bbl       |   80.94   | -0.70%   | +4.84%   | +40.96%   | +44.15%   | 42.0%     | -0.2σ        | 55.99 – 112.95 (44%)     |
| Gold         | USD/oz        | 3669.1    | -1.75%   | -1.99%   | -15.48%   | -15.93%   | 28.7%     | -0.9σ        | 3515.40 – 5318.40 (9%)   |
| Soja         | USD/t         |  466.55   | +0.81%   | +0.44%   | +23.22%   | +20.67%   | 12.1%     | +0.8σ        | 375.98 – 487.96 (81%)    |
| US 10Y Yield | % anual       |    4.98   | +0.8 bps | +9.6 bps | +81.6 bps | +86.3 bps | 5.1 bps/d | +0.2σ        | 3.96 – 5.31 (75%)        |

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
