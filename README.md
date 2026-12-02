# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **2026-12-02 16:56 UTC***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
- **Frente cambiario UY/Brasil:** `USD/UYU` cerró en **40.91** (+0.00% 1D | +4.80% YTD | pos. 52S: 100%) y el cruce bilateral **BRL/UYU** en **7.38** (-1.07% YTD), frente a un dólar global (**DXY**) en **+6.70% YTD**.
- **Costos locales vs. Dólar:** la **UI (BCU)** acumula **+4.70% YTD** vs. **+4.80% YTD** del `USD/UYU` (brecha real **+0.10 p.p.**, dólar por encima de la inflación medida en UI).
- **Drivers globales (financiamiento y energía):** Tasa US 10Y en **5.07%** (+90.9 bps YTD) • WTI en **$86.59** (+50.80% YTD) • Oro en **$3667.9** (-15.51% YTD).
- **Alertas activas (5):** USD/UYU en máximo anual (100% del rango 52S); USD/ARS en máximo anual (100% del rango 52S); DXY en máximo anual (100% del rango 52S).

## 🚨 Radar de Alertas del Día
- **[HIGH] USD/UYU en máximo anual (100% del rango 52S):** Cierre en 40.91 (+4.80% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] USD/ARS en máximo anual (100% del rango 52S):** Cierre en 1616.0 (+11.33% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[HIGH] DXY en máximo anual (100% del rango 52S):** Cierre en 104.87 (+6.70% YTD). *(Revisar cobertura cambiaria, costos de reposición o ajuste de listas de precios.)*
- **[MEDIUM] Presión semanal acumulada en USD/BRL (-5.43% en 5D):** Volatilidad 20D actual: 18.6%. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*
- **[MEDIUM] Presión semanal acumulada en US 10Y Yield (+22.4 bps en 5D):** Volatilidad 20D actual: 6.6 bps/d. *(Monitorear impacto en capital de trabajo y márgenes de la semana.)*

---

## 📊 Resumen de Mercado
| Activo       | Unidad        |    Último | Var 1D   | Var 5D    | YTD       | 1A        | Vol 20D   | Z-Score 1D   | Rango 52S                |
|:-------------|:--------------|----------:|:---------|:----------|:----------|:----------|:----------|:-------------|:-------------------------|
| USD/UYU      | UYU           |   40.91   | +0.00%   | +0.36%    | +4.80%    | +4.49%    | 2.8%      | -0.5σ        | 37.45 – 40.91 (100%)     |
| USD/BRL      | BRL           |    5.58   | +0.29%   | -5.43%    | +1.96%    | +4.25%    | 18.6%     | +0.1σ        | 4.91 – 5.95 (65%)        |
| BRL/UYU      | UYU/BRL       |    7.38   | +0.00%   | +2.34%    | -1.07%    | -2.30%    | 21.3%     | +0.3σ        | 7.19 – 8.38 (16%)        |
| USD/ARS      | ARS (Oficial) | 1616      | +0.37%   | +1.48%    | +11.33%   | +11.35%   | 15.5%     | +0.2σ        | 1354.73 – 1616.00 (100%) |
| UI (BCU)     | UYU/UI        |    6.7251 | +0.02%   | +0.14%    | +4.70%    | +4.86%    | 0.3%      | n/a          | 6.41 – 6.73 (100%)       |
| DXY          | Índice        |  104.87   | +0.14%   | +1.15%    | +6.70%    | +5.54%    | 5.5%      | +0.0σ        | 96.22 – 104.87 (100%)    |
| WTI Oil      | USD/bbl       |   86.59   | +0.21%   | +3.48%    | +50.80%   | +47.66%   | 38.3%     | +0.2σ        | 55.27 – 112.95 (54%)     |
| Gold         | USD/oz        | 3667.9    | +1.11%   | +3.74%    | -15.51%   | -13.10%   | 32.2%     | +0.7σ        | 3515.40 – 5318.40 (8%)   |
| US 10Y Yield | % anual       |    5.07   | +1.8 bps | +22.4 bps | +90.9 bps | +98.6 bps | 6.6 bps/d | +0.2σ        | 3.96 – 5.31 (82%)        |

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
