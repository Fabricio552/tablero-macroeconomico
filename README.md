# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **2026-12-10 09:51 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Brasil:** `USD/UYU` cerró en **41.32** (+0.00% 1D | +5.84% YTD | pos. 52S: 99%) y el cruce bilateral **BRL/UYU** en **7.62** (+2.13% YTD), frente a un dólar global (**DXY**) en **+6.64% YTD**.
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.81% YTD** vs. **+5.84% YTD** del `USD/UYU` (brecha real **+1.03 p.p.**, dólar por encima de la inflación medida en UI).
- **Drivers globales (financiamiento y energía):** Tasa US 10Y en **4.94%** (+77.4 bps YTD) • WTI en **$82.2** (+43.16% YTD) • Oro en **$3786.6** (-12.77% YTD).
- **Alertas activas (2):** USD/UYU en máximo anual (99% del rango 52S); USD/ARS en máximo anual (100% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (99% del rango 52S):** Cierre en 41.32 (+5.84% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1624.0 (+11.89% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D    | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:----------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.32   | +0.00%   | +0.51%    | +5.84%    | +5.34%    | 3.6%      | -0.4σ        | 37.45 – 41.36 (99%)      |
| USD/BRL      | BRL           |    5.7    | -0.23%   | +1.96%    | +4.05%    | +4.90%    | 18.5%     | -0.3σ        | 4.91 – 5.95 (76%)        |
| BRL/UYU      | UYU/BRL       |    7.62   | +0.00%   | +1.07%    | +2.13%    | +0.49%    | 23.1%     | +0.1σ        | 7.19 – 8.38 (37%)        |
| USD/ARS      | ARS (Oficial) | 1624      | +0.17%   | +0.49%    | +11.89%   | +12.78%   | 15.3%     | -0.1σ        | 1354.73 – 1624.00 (100%) |
| UI (BCU)     | UYU/UI        |    6.7324 | +0.01%   | +0.09%    | +4.81%    | +4.91%    | 0.3%      | n/a          | 6.42 – 6.73 (100%)       |
| DXY          | Índice        |  104.8    | +0.15%   | -0.23%    | +6.64%    | +6.09%    | 3.8%      | +0.2σ        | 96.22 – 105.04 (97%)     |
| WTI Oil      | USD/bbl       |   82.2    | +0.23%   | -2.56%    | +43.16%   | +40.61%   | 34.5%     | +0.2σ        | 55.27 – 112.95 (47%)     |
| Gold         | USD/oz        | 3786.6    | -0.40%   | +0.42%    | -12.77%   | -10.37%   | 31.4%     | -0.1σ        | 3515.40 – 5318.40 (15%)  |
| US 10Y Yield | % anual       |    4.94   | +0.0 bps | -13.9 bps | +77.4 bps | +77.3 bps | 5.6 bps/d | +0.1σ        | 3.96 – 5.31 (72%)        |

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
