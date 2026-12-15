# 🌎 Monitor Macroeconómico & Riesgo Cambiario V3 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`, incluida **Soja en USD/t**), datos oficiales del **Banco Central del Uruguay (USD/UYU, BRL/UYU, UI y UR)** y **dólar financiero argentino (MEP / Blue)**, con detección de anomalías (`Z-Score`), alertas por precio objetivo, histórico en CSV, vista **Imprimir / PDF** y un **simulador interactivo de márgenes y caja** con evolución histórica de 12 meses.

*Última actualización automática: **2026-12-15 03:24 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o visitá GitHub Pages).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Región:** `USD/UYU` cerró en **41.56** (+0.13% 1D | +6.46% YTD | pos. 52S: 100%) y el cruce bilateral **BRL/UYU** en **7.56** (+1.23% YTD), frente a un dólar global (**DXY**) en **+7.80% YTD** (Argentina MEP **1665**, brecha **+5.0%** vs. oficial).
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.85% YTD** vs. **+6.46% YTD** del `USD/UYU` (brecha real **+1.61 p.p.**, dólar por encima de la inflación medida en UI) · `UR (BCU)` en **1951.01** (+5.94% YTD).
- **Drivers globales (tasas y commodities):** Tasa US 10Y en **4.86%** (+69.6 bps YTD) • WTI en **$77.4** (+34.80% YTD) • Oro en **$3716.7** (-14.38% YTD) • Soja en **$458.01/t** (+20.96% YTD).
- **Alertas activas (4):** USD/UYU en máximo anual (100% del rango 52S); Movimiento diario atípico en USD/ARS (-2.51%); DXY en máximo anual (100% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (100% del rango 52S):** Cierre en 41.56 (+6.46% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] Movimiento diario atípico en USD/ARS (-2.51%):** Desvío de -2.9σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*
- **[HIGH] DXY en máximo anual (100% del rango 52S):** Cierre en 105.94 (+7.80% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Presión semanal acumulada en WTI Oil (-5.14% en 5D):** Volatilidad 20D actual: 38.3%. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*
- **[INFO] Tipo de cambio por encima de la UI (+1.61 p.p. YTD):** USD/UYU +6.46% YTD vs. UI (BCU) +4.85% YTD. *(Mejora competitividad exportadora; vigilar traslado a precios de bienes importados.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |   Último | Var 1D   | Var 5D    | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|---------:|:---------|:----------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.56  | +0.13%   | +1.04%    | +6.46%    | +6.72%    | 3.9%      | +0.1σ        | 37.45 – 41.56 (100%)     |
| USD/BRL      | BRL           |    5.74  | -0.55%   | +0.76%    | +4.89%    | +6.01%    | 19.3%     | -0.6σ        | 4.91 – 5.95 (80%)        |
| BRL/UYU      | UYU/BRL       |    7.56  | -0.97%   | +0.12%    | +1.23%    | -0.08%    | 23.0%     | -0.6σ        | 7.19 – 8.38 (31%)        |
| USD/ARS      | ARS (Oficial) | 1586.74  | -2.51%   | -2.20%    | +9.32%    | +10.13%   | 18.2%     | -2.9σ        | 1354.73 – 1627.57 (85%)  |
| USD/ARS MEP  | ARS (MEP)     | 1665.4   | +0.38%   | +0.15%    | +10.92%   | +11.29%   | 25.3%     | +0.1σ        | 1396.50 – 1743.10 (78%)  |
| USD/ARS Blue | ARS (Blue)    | 1680     | +0.60%   | +1.20%    | +9.80%    | +13.51%   | 12.7%     | +0.3σ        | 1390.00 – 1710.00 (91%)  |
| UI (BCU)     | UYU/UI        |    6.735 | +0.03%   | +0.07%    | +4.85%    | +4.93%    | 0.2%      | n/a          | 6.42 – 6.74 (100%)       |
| UR (BCU)     | UYU/UR        | 1951.01  | +0.00%   | +0.00%    | +5.94%    | +5.94%    | 0.4%      | n/a          | 1841.56 – 1951.01 (100%) |
| DXY          | Índice        |  105.94  | +0.41%   | +1.25%    | +7.80%    | +7.94%    | 5.2%      | +1.0σ        | 96.22 – 105.94 (100%)    |
| WTI Oil      | USD/bbl       |   77.4   | +0.26%   | -5.14%    | +34.80%   | +36.22%   | 38.3%     | +0.4σ        | 55.27 – 112.95 (38%)     |
| Gold         | USD/oz        | 3716.7   | -0.72%   | -1.80%    | -14.38%   | -14.27%   | 31.8%     | -0.3σ        | 3515.40 – 5318.40 (11%)  |
| Soja         | USD/t         |  458.01  | -1.40%   | -0.66%    | +20.96%   | +16.31%   | 12.4%     | -2.0σ        | 375.98 – 487.96 (73%)    |
| US 10Y Yield | % anual       |    4.86  | -2.4 bps | -14.5 bps | +69.6 bps | +67.7 bps | 5.5 bps/d | -0.2σ        | 3.96 – 5.31 (66%)        |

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
