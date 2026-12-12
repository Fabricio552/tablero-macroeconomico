# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **2026-12-12 11:18 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Brasil:** `USD/UYU` cerró en **41.51** (-0.06% 1D | +6.33% YTD | pos. 52S: 99%) y el cruce bilateral **BRL/UYU** en **7.63** (+2.22% YTD), frente a un dólar global (**DXY**) en **+7.36% YTD**.
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.82% YTD** vs. **+6.33% YTD** del `USD/UYU` (brecha real **+1.51 p.p.**, dólar por encima de la inflación medida en UI).
- **Drivers globales (financiamiento y energía):** Tasa US 10Y en **4.88%** (+72.0 bps YTD) • WTI en **$77.2** (+34.45% YTD) • Oro en **$3743.7** (-13.76% YTD).
- **Alertas activas (6):** USD/UYU en máximo anual (99% del rango 52S); USD/ARS en máximo anual (100% del rango 52S); DXY en máximo anual (98% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (99% del rango 52S):** Cierre en 41.51 (+6.33% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1627.57 (+12.13% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (98% del rango 52S):** Cierre en 105.51 (+7.36% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Movimiento diario atípico en USD/BRL (+1.74%):** Desvío de +1.4σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*
- **[MEDIUM] Movimiento diario atípico en WTI Oil (-5.75%):** Desvío de -2.5σ respecto a su volatilidad de últimos 20 días hábiles. *(Validar si responde a shock global (DXY/US 10Y) o evento puntual antes de fijar precio.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |   Último | Var 1D   | Var 5D    | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|---------:|:---------|:----------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   41.51  | -0.06%   | +0.68%    | +6.33%    | +6.14%    | 4.0%      | -0.7σ        | 37.45 – 41.54 (99%)      |
| USD/BRL      | BRL           |    5.78  | +1.74%   | +2.07%    | +5.47%    | +6.84%    | 19.2%     | +1.4σ        | 4.91 – 5.95 (83%)        |
| BRL/UYU      | UYU/BRL       |    7.63  | -0.43%   | +0.30%    | +2.22%    | +0.87%    | 22.9%     | -0.2σ        | 7.19 – 8.38 (37%)        |
| USD/ARS      | ARS (Oficial) | 1627.57  | +0.19%   | +0.63%    | +12.13%   | +13.30%   | 15.3%     | -0.1σ        | 1354.73 – 1627.57 (100%) |
| UI (BCU)     | UYU/UI        |    6.733 | +0.01%   | +0.08%    | +4.82%    | +4.91%    | 0.3%      | n/a          | 6.42 – 6.73 (100%)       |
| DXY          | Índice        |  105.51  | -0.15%   | +0.58%    | +7.36%    | +7.23%    | 5.0%      | -0.9σ        | 96.22 – 105.67 (98%)     |
| WTI Oil      | USD/bbl       |   77.2   | -5.75%   | -7.16%    | +34.45%   | +34.40%   | 39.4%     | -2.5σ        | 55.27 – 112.95 (38%)     |
| Gold         | USD/oz        | 3743.7   | -0.06%   | -1.05%    | -13.76%   | -13.51%   | 31.8%     | +0.1σ        | 3515.40 – 5318.40 (13%)  |
| US 10Y Yield | % anual       |    4.88  | -4.6 bps | -13.9 bps | +72.0 bps | +68.9 bps | 5.5 bps/d | -0.7σ        | 3.96 – 5.31 (68%)        |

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
