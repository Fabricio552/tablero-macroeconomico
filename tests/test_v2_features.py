from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
import pytest

from src.analyze import (
    build_weekly_summary,
    compute_correlations,
    compute_summary_metrics,
    detect_alerts,
    format_email_report,
    format_whatsapp_report,
    generate_morning_brief,
    parse_custom_alert_rules,
    save_history_snapshot,
    send_optional_alerts,
)
from src.extract import (
    SOYBEAN_CENTS_BU_TO_USD_TON,
    _extract_close_frame,
    enrich_with_local_macro,
    filter_business_days,
    parse_argentina_dollar_series,
    parse_datos_uruguay_series,
    sanitize_isolated_spikes,
)


def test_sanitize_isolated_spikes_filters_single_day_glitches():
    dates = pd.date_range("2026-05-05", periods=5, freq="B")
    dirty = pd.Series([7.90, 7.92, 0.029, 7.95, 7.98], index=dates)
    cleaned = sanitize_isolated_spikes(dirty)
    assert pd.isna(cleaned.iloc[2])
    assert cleaned.ffill().iloc[2] == pytest.approx(7.92)


def test_parse_datos_uruguay_series_sorts_and_deduplicates():
    payload = {
        "data": [
            {"date": "2026-11-25", "value": 6.720},
            {"date": "2026-11-24", "value": 6.715},
            {"date": "2026-11-25", "value": 6.729},
        ]
    }
    series = parse_datos_uruguay_series(payload, name="UI (BCU)")
    assert list(series.index.strftime("%Y-%m-%d")) == ["2026-11-24", "2026-11-25"]
    assert series.iloc[-1] == pytest.approx(6.729)


def test_enrich_with_local_macro_uses_bcu_and_falls_back_to_cross():
    dates = pd.date_range("2026-01-02", periods=25, freq="B")
    raw_close = pd.DataFrame(
        {
            "USD/UYU": np.linspace(39.0, 40.5, 25),
            "USD/BRL": np.linspace(5.0, 5.5, 25),
        },
        index=dates,
    )

    def fake_bcu(url: str, name: str, limit: int = 350) -> pd.Series:
        if "ui" in url:
            return pd.Series(np.linspace(6.3, 6.7, 25), index=dates, name=name)
        return pd.Series(dtype=float, name=name)

    enriched, sources = enrich_with_local_macro(raw_close, bcu_fetcher=fake_bcu)
    assert "BRL/UYU" in enriched.columns
    assert "UI (BCU)" in enriched.columns
    assert "Cruce derivado" in sources["brl_uyu"]
    assert "BCU" in sources["ui_bcu"]
    assert enriched["BRL/UYU"].iloc[-1] == pytest.approx(40.5 / 5.5)


def test_soybeans_conversion_ur_monthly_alignment_and_argentina_mep_blue():
    # 1) ZS=F converts US cents/bu -> USD/t cleanly
    dates = pd.bdate_range("2026-01-05", periods=25)
    cols = pd.MultiIndex.from_product([["Close"], ["UYU=X", "BRL=X", "ZS=F"]], names=["Price", "Ticker"])
    raw = pd.DataFrame(
        np.column_stack([
            np.linspace(39.0, 40.5, 25),
            np.linspace(5.4, 5.6, 25),
            np.full(25, 1200.0),
        ]),
        index=dates,
        columns=cols,
    )
    close_df = _extract_close_frame(raw)
    assert "Soja" in close_df.columns
    assert close_df["Soja"].iloc[-1] == pytest.approx(1200.0 * SOYBEAN_CENTS_BU_TO_USD_TON)

    # 2) Monthly UR BCU aligns across daily business dates + AR MEP/Blue parsed and enriched
    def fake_bcu(url: str, name: str, limit: int = 350) -> pd.Series:
        if "/ur" in url:
            return pd.Series(
                [1940.0, 1951.01],
                index=pd.to_datetime(["2026-01-01", "2026-02-01"]),
                name=name,
            )
        if "/ui" in url:
            return pd.Series(np.linspace(6.40, 6.45, 25), index=dates, name=name)
        return pd.Series(dtype=float, name=name)

    def fake_ar(url: str, name: str) -> pd.Series:
        records = [
            {"casa": "bolsa" if "bolsa" in url else "blue", "compra": 1600.0, "venta": 1650.0 + i, "fecha": d.strftime("%Y-%m-%d")}
            for i, d in enumerate(dates)
        ]
        return parse_argentina_dollar_series(records, name=name)

    enriched, sources = enrich_with_local_macro(close_df, bcu_fetcher=fake_bcu, ar_fetcher=fake_ar)
    assert "UR (BCU)" in enriched.columns
    assert "USD/ARS MEP" in enriched.columns
    assert "USD/ARS Blue" in enriched.columns
    assert enriched["UR (BCU)"].iloc[0] == pytest.approx(1940.0)
    assert enriched["UR (BCU)"].iloc[-1] == pytest.approx(1951.01)
    assert "ArgentinaDatos" in sources["ar_fx"]

    # UR (BCU) excluded from market correlations and formatted with 2 decimals
    corr = compute_correlations(enriched, window=20)
    assert "UR (BCU)" not in corr.columns
    assert "Soja" in corr.columns
    summary = compute_summary_metrics(enriched).set_index("Activo")
    assert summary.loc["UR (BCU)", "Z-Score 1D"] == "n/a"
    assert int(summary.loc["UR (BCU)", "decimals"]) == 2
    assert int(summary.loc["UI (BCU)", "decimals"]) == 4


def test_correlations_exclude_non_market_ui_index():
    dates = pd.date_range("2026-01-02", periods=10, freq="B")
    df = pd.DataFrame(
        {
            "USD/UYU": [39.0, 39.2, 39.1, 39.4, 39.5, 39.8, 39.7, 40.0, 40.1, 40.5],
            "BRL/UYU": [7.1, 7.2, 7.15, 7.25, 7.3, 7.35, 7.32, 7.4, 7.45, 7.5],
            "UI (BCU)": np.linspace(6.4, 6.5, 10),
        },
        index=dates,
    )
    corr = compute_correlations(df, window=10)
    assert "UI (BCU)" not in corr.columns
    assert list(corr.columns) == ["USD/UYU", "BRL/UYU"]


def test_detect_alerts_and_morning_brief_identify_shock_and_52w_high():
    dates = pd.bdate_range("2025-12-20", periods=30)
    uyu = np.concatenate([np.full(28, 39.0), [39.02, 41.50]])
    ui = np.linspace(6.40, 6.45, 30)
    brl_uyu = np.linspace(7.20, 7.40, 30)
    us10y = np.linspace(4.20, 4.90, 30)

    df = pd.DataFrame(
        {
            "USD/UYU": uyu,
            "BRL/UYU": brl_uyu,
            "UI (BCU)": ui,
            "US 10Y Yield": us10y,
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    alerts = detect_alerts(summary)
    titles = " | ".join(a["title"] for a in alerts)

    assert "USD/UYU en máximo anual" in titles
    assert "Movimiento diario atípico en USD/UYU" in titles
    assert "Tipo de cambio por encima de la UI" in titles

    brief = generate_morning_brief(summary, alerts)
    assert len(brief) == 4
    assert "USD/UYU" in brief[0]
    assert "UI (BCU)" in brief[1]


def test_save_history_snapshot_merges_without_duplicates(tmp_path):
    csv_path = tmp_path / "data" / "macro_history.csv"
    d1 = pd.date_range("2026-11-20", periods=3, freq="B")
    df1 = pd.DataFrame({"USD/UYU": [40.0, 40.1, 40.2]}, index=d1)
    save_history_snapshot(df1, str(csv_path))

    d2 = pd.date_range("2026-11-23", periods=3, freq="B")
    df2 = pd.DataFrame({"USD/UYU": [40.15, 40.3, 40.5]}, index=d2)
    merged = save_history_snapshot(df2, str(csv_path))

    assert len(merged) == 4
    assert merged.loc[pd.Timestamp("2026-11-23"), "USD/UYU"] == pytest.approx(40.15)
    assert merged.loc[pd.Timestamp("2026-11-25"), "USD/UYU"] == pytest.approx(40.5)


def test_filter_business_days_drops_weekends_future_utc_and_incomplete_tail():
    dates = pd.to_datetime(
        [
            "2026-12-10",  # Thu - complete
            "2026-12-11",  # Fri - complete
            "2026-12-12",  # Sat - weekend
            "2026-12-13",  # Sun - weekend futures open
            "2026-12-14",  # Mon - incomplete trailing (only 1 of 4 valid)
            "2026-12-15",  # Tue - next UTC day leak
        ]
    )
    df = pd.DataFrame(
        {
            "USD/UYU": [41.54, 41.51, 41.51, np.nan, np.nan, np.nan],
            "USD/BRL": [5.68, 5.77, np.nan, np.nan, 5.74, 5.75],
            "DXY": [105.67, 105.51, np.nan, 105.53, np.nan, np.nan],
            "WTI Oil": [81.91, 77.20, np.nan, 77.69, np.nan, np.nan],
        },
        index=dates,
    )
    uy_night = datetime(2026, 12, 14, 23, 30, tzinfo=timezone(timedelta(hours=-3)))
    cleaned = filter_business_days(df, as_of_uy=uy_night, min_market_coverage=0.5)
    assert list(cleaned.index.strftime("%Y-%m-%d")) == ["2026-12-10", "2026-12-11"]

    # When Monday IS complete (>= 50% valid), keep Monday and still cut Tuesday + weekend
    df.loc[pd.Timestamp("2026-12-14"), ["USD/UYU", "DXY", "WTI Oil"]] = [41.56, 105.95, 77.31]
    cleaned_complete = filter_business_days(df, as_of_uy=uy_night, min_market_coverage=0.5)
    assert list(cleaned_complete.index.strftime("%Y-%m-%d")) == ["2026-12-10", "2026-12-11", "2026-12-14"]


def test_save_history_snapshot_scrubs_weekends_and_future_rows(tmp_path):
    csv_path = tmp_path / "data" / "macro_history.csv"
    dirty = pd.DataFrame(
        {"USD/UYU": [41.51, 41.51, 41.56, 41.56]},
        index=pd.to_datetime(["2026-12-11", "2026-12-13", "2026-12-14", "2026-12-15"]),
    )
    dirty.index.name = "Date"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    dirty.to_csv(csv_path)

    fresh = pd.DataFrame(
        {"USD/UYU": [41.51, 41.56]},
        index=pd.to_datetime(["2026-12-11", "2026-12-14"]),
    )
    merged = save_history_snapshot(fresh, str(csv_path), max_date=fresh.index.max())
    assert list(merged.index.strftime("%Y-%m-%d")) == ["2026-12-11", "2026-12-14"]


def _clear_notification_env(monkeypatch):
    for var in (
        "SLACK_WEBHOOK_URL",
        "TELEGRAM_BOT_TOKEN",
        "TELEGRAM_CHAT_ID",
        "DASHBOARD_URL",
        "CUSTOM_ALERT_RULES",
        "GITHUB_REPOSITORY",
        "EMAIL_FROM",
        "EMAIL_PASSWORD",
        "EMAIL_TO",
        "EMAIL_SMTP_HOST",
        "EMAIL_SMTP_PORT",
        "CALLMEBOT_PHONE",
        "CALLMEBOT_APIKEY",
        "TWILIO_ACCOUNT_SID",
        "TWILIO_AUTH_TOKEN",
        "TWILIO_WHATSAPP_FROM",
        "TWILIO_WHATSAPP_TO",
        "WHATSAPP_WEBHOOK_URL",
        "WHATSAPP_WEBHOOK_TOKEN",
        "WHATSAPP_WEBHOOK_TO",
    ):
        monkeypatch.delenv(var, raising=False)


def test_send_optional_alerts_noop_without_env(monkeypatch):
    _clear_notification_env(monkeypatch)
    alerts = [{"severity": "high", "title": "Test", "detail": "D", "action": "A"}]
    assert send_optional_alerts(alerts, ["Brief"], "2026-11-25") is False


def test_format_whatsapp_report_includes_quotes_alerts_and_link(monkeypatch):
    _clear_notification_env(monkeypatch)
    dates = pd.bdate_range("2026-11-01", periods=10)
    df = pd.DataFrame(
        {
            "USD/UYU": np.linspace(39.8, 40.77, 10),
            "BRL/UYU": np.linspace(7.4, 7.22, 10),
            "UI (BCU)": np.linspace(6.68, 6.7172, 10),
            "DXY": np.linspace(102.5, 103.77, 10),
            "USD/BRL": np.linspace(5.80, 5.74, 10),
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    alerts = detect_alerts(summary)
    brief = generate_morning_brief(summary, alerts)

    msg_alert = format_whatsapp_report(alerts, brief, "2026-11-26", summary_df=summary)
    assert "Monitor Macro UY/LatAm — 2026-11-26" in msg_alert
    assert "USD/UYU: *40.77*" in msg_alert
    assert "BRL/UYU: *7.22*" in msg_alert
    assert "UI (BCU): *6.7172*" in msg_alert
    assert "DXY: *103.77*" in msg_alert
    assert "https://fabricio552.github.io/tablero-macroeconomico/" in msg_alert
    assert "**" not in msg_alert
    assert len(msg_alert) <= 1550

    calm_alerts = [{"severity": "info", "asset": "Mercado", "title": "Sin alertas", "detail": "Normal", "action": "Ok"}]
    msg_calm = format_whatsapp_report(calm_alerts, brief, "2026-11-26", summary_df=summary)
    assert "Sin alertas críticas hoy" in msg_calm


def test_send_optional_alerts_twilio_whatsapp_sends_daily_even_without_critical_alerts(monkeypatch):
    _clear_notification_env(monkeypatch)
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "AC123")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "secret")
    monkeypatch.setenv("TWILIO_WHATSAPP_TO", "+59899111222, whatsapp:+59899333444")
    monkeypatch.setenv("GITHUB_REPOSITORY", "Fabricio552/tablero-macroeconomico")

    calls = []

    class DummyResp:
        def raise_for_status(self):
            return None

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return DummyResp()

    monkeypatch.setattr("src.analyze.requests.post", fake_post)

    calm_alerts = [{"severity": "info", "asset": "Mercado", "title": "Normal", "detail": "Ok", "action": "Ok"}]
    dates = pd.bdate_range("2026-11-01", periods=8)
    df = pd.DataFrame({"USD/UYU": np.full(8, 40.50), "DXY": np.full(8, 103.5)}, index=dates)
    summary = compute_summary_metrics(df)

    ok = send_optional_alerts(calm_alerts, ["**Costos locales:** sin cambios"], "2026-11-26", summary_df=summary)
    assert ok is True
    assert len(calls) == 2
    assert calls[0][0] == "https://api.twilio.com/2010-04-01/Accounts/AC123/Messages.json"
    assert calls[0][1]["auth"] == ("AC123", "secret")
    assert calls[0][1]["data"]["From"] == "whatsapp:+14155238886"
    assert calls[0][1]["data"]["To"] == "whatsapp:+59899111222"
    assert calls[1][1]["data"]["To"] == "whatsapp:+59899333444"
    assert "Sin alertas críticas hoy" in calls[0][1]["data"]["Body"]
    assert "https://fabricio552.github.io/tablero-macroeconomico/" in calls[0][1]["data"]["Body"]


def test_send_optional_alerts_whatsapp_webhook_and_evolution_mode(monkeypatch):
    _clear_notification_env(monkeypatch)
    monkeypatch.setenv("WHATSAPP_WEBHOOK_URL", "https://hooks.example.com/macro-wa")
    monkeypatch.setenv("WHATSAPP_WEBHOOK_TOKEN", "tok-99")
    monkeypatch.setenv("DASHBOARD_URL", "https://mi-tablero.example.com/")

    calls = []

    class DummyResp:
        def raise_for_status(self):
            return None

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return DummyResp()

    monkeypatch.setattr("src.analyze.requests.post", fake_post)

    alerts = [{"severity": "high", "asset": "USD/UYU", "title": "Tope 52S", "detail": "40.77", "action": "Cubrir"}]
    assert send_optional_alerts(alerts, ["Resumen"], "2026-11-26") is True
    assert len(calls) == 1
    _, kwargs = calls[0]
    assert kwargs["headers"]["Authorization"] == "Bearer tok-99"
    assert kwargs["headers"]["apikey"] == "tok-99"
    assert kwargs["json"]["alerts_count"] == 1
    assert kwargs["json"]["has_critical_alerts"] is True
    assert kwargs["json"]["dashboard_url"] == "https://mi-tablero.example.com/"

    # Evolution API /message/sendText mode with group/target ID
    calls.clear()
    monkeypatch.setenv("WHATSAPP_WEBHOOK_URL", "https://evo.example.com/message/sendText/finanzas")
    monkeypatch.setenv("WHATSAPP_WEBHOOK_TO", "12036300112233@g.us")
    assert send_optional_alerts(alerts, ["Resumen"], "2026-11-26") is True
    assert calls[0][1]["json"]["number"] == "12036300112233@g.us"
    assert "text" in calls[0][1]["json"]
    assert set(calls[0][1]["json"].keys()) == {"number", "text"}


def test_send_optional_alerts_callmebot_whatsapp(monkeypatch):
    _clear_notification_env(monkeypatch)
    monkeypatch.setenv("CALLMEBOT_PHONE", "+598 99 123-456")
    monkeypatch.setenv("CALLMEBOT_APIKEY", "7654321")

    calls = []

    class DummyResp:
        def raise_for_status(self):
            return None

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return DummyResp()

    monkeypatch.setattr("src.analyze.requests.get", fake_get)

    calm_alerts = [{"severity": "info", "asset": "Mercado", "title": "Normal", "detail": "Ok", "action": "Ok"}]
    ok = send_optional_alerts(calm_alerts, ["Resumen diario"], "2026-11-26")
    assert ok is True
    assert len(calls) == 1
    url, kwargs = calls[0]
    assert url == "https://api.callmebot.com/whatsapp.php"
    assert kwargs["params"]["phone"] == "+59899123456"
    assert kwargs["params"]["apikey"] == "7654321"
    assert len(kwargs["params"]["text"]) <= 1150
    assert "Sin alertas críticas hoy" in kwargs["params"]["text"]


def test_format_email_report_renders_table_html_and_cid():
    dates = pd.bdate_range("2026-11-01", periods=10)
    df = pd.DataFrame(
        {
            "USD/UYU": np.linspace(39.8, 40.77, 10),
            "UI (BCU)": np.linspace(6.68, 6.7172, 10),
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    alerts = detect_alerts(summary)
    brief = generate_morning_brief(summary, alerts)

    subject, plain_text, html_body = format_email_report(
        alerts=alerts,
        brief=brief,
        date_str="2026-11-26",
        summary_df=summary,
        dashboard_url="https://fabricio552.github.io/tablero-macroeconomico/",
        chart_cid="chart123@tablero.local",
    )
    assert "[ALERTA]" in subject
    assert "40.77" in plain_text
    assert "USD/UYU" in html_body
    assert "6.7172" in html_body
    assert "cid:chart123@tablero.local" in html_body
    assert "https://fabricio552.github.io/tablero-macroeconomico/" in html_body
    assert "[CIERRE SEMANAL]" not in subject


def test_custom_price_alert_rules_trigger_and_prioritize(monkeypatch):
    parsed = parse_custom_alert_rules(
        "usd/uyu >= 41,00 | Techo Q4; BRL/UYU <= 7.60\nmalformed_rule; WTI Oil > 120"
    )
    assert len(parsed) == 3
    assert parsed[0] == {"asset": "usd/uyu", "op": ">=", "threshold": 41.0, "label": "Techo Q4"}

    dates = pd.bdate_range("2026-11-01", periods=10)
    df = pd.DataFrame(
        {
            "USD/UYU": np.linspace(40.0, 41.50, 10),
            "BRL/UYU": np.linspace(7.80, 7.45, 10),
            "WTI Oil": np.linspace(80.0, 82.0, 10),
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    monkeypatch.setenv("CUSTOM_ALERT_RULES", "usd/uyu >= 41,00 | Techo Q4; BRL/UYU <= 7.50; WTI Oil >= 95")

    alerts = detect_alerts(summary)
    assert alerts[0]["severity"] == "high"
    assert "Objetivo alcanzado: USD/UYU >= 41.00 (Techo Q4)" in alerts[0]["title"]
    titles = " | ".join(a["title"] for a in alerts)
    assert "Objetivo alcanzado: BRL/UYU <= 7.50" in titles
    assert "WTI Oil >= 95" not in titles


def test_friday_weekly_summary_included_in_email_report():
    dates = pd.bdate_range("2026-12-01", periods=14)
    df = pd.DataFrame(
        {
            "USD/UYU": np.linspace(40.5, 41.8, 14),
            "BRL/UYU": np.linspace(7.6, 7.4, 14),
            "UI (BCU)": np.linspace(6.70, 6.74, 14),
            "WTI Oil": np.linspace(86.0, 77.0, 14),
            "US 10Y Yield": np.linspace(5.05, 4.86, 14),
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    alerts = detect_alerts(summary, custom_rules="")
    brief = generate_morning_brief(summary, alerts)

    # Monday 2026-12-14 -> no weekly summary
    assert build_weekly_summary(summary, "2026-12-14") is None

    # Friday 2026-12-18 -> weekly edition active
    wk = build_weekly_summary(summary, "2026-12-18")
    assert wk is not None
    assert wk["top_gainer"][0] == "USD/UYU"
    assert wk["top_loser"][0] == "WTI Oil"

    subj_fri, plain_fri, html_fri = format_email_report(
        alerts=alerts,
        brief=brief,
        date_str="2026-12-18",
        summary_df=summary,
    )
    assert "[CIERRE SEMANAL" in subj_fri
    assert "BALANCE DE LA SEMANA (2026-12-18)" in plain_fri
    assert "Balance de la semana (cierre viernes 2026-12-18)" in html_fri
    assert "brecha semanal" in html_fri


def test_send_optional_alerts_email_gmail_ssl_and_starttls_with_chart(monkeypatch, tmp_path):
    _clear_notification_env(monkeypatch)
    monkeypatch.setenv("EMAIL_FROM", "mi.correo@gmail.com")
    monkeypatch.setenv("EMAIL_PASSWORD", "abcd efgh ijkl mnop")

    chart_file = tmp_path / "macro_dashboard.png"
    chart_file.write_bytes(b"\x89PNG\r\n\x1a\nfake-png")

    events = []

    class DummySMTP:
        def __init__(self, host, port, **kwargs):
            events.append(("init", host, port))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def ehlo(self):
            events.append(("ehlo",))

        def starttls(self, **kwargs):
            events.append(("starttls",))

        def login(self, user, password):
            events.append(("login", user, password))

        def send_message(self, msg):
            events.append(("send", msg))

    monkeypatch.setattr("src.analyze.smtplib.SMTP_SSL", DummySMTP)
    monkeypatch.setattr("src.analyze.smtplib.SMTP", DummySMTP)

    calm = [{"severity": "info", "asset": "Mercado", "title": "Normal", "detail": "Ok", "action": "Ok"}]
    ok_ssl = send_optional_alerts(calm, ["Brief diario"], "2026-11-26", chart_path=str(chart_file))
    assert ok_ssl is True
    assert ("init", "smtp.gmail.com", 465) in events
    assert ("login", "mi.correo@gmail.com", "abcdefghijklmnop") in events

    sent_msg = [item[1] for item in events if item[0] == "send"][0]
    assert sent_msg["To"] == "mi.correo@gmail.com"
    assert "Cierre 2026-11-26" in sent_msg["Subject"]
    related_parts = [p for p in sent_msg.walk() if p.get_content_type() == "image/png"]
    assert len(related_parts) == 1
    assert related_parts[0].get_payload(decode=True) == b"\x89PNG\r\n\x1a\nfake-png"

    # Custom SMTP over STARTTLS port 587 with multiple recipients
    events.clear()
    monkeypatch.setenv("EMAIL_SMTP_HOST", "smtp.office365.com")
    monkeypatch.setenv("EMAIL_SMTP_PORT", "587")
    monkeypatch.setenv("EMAIL_TO", "equipo@empresa.com, finanzas@empresa.com")
    ok_tls = send_optional_alerts(calm, ["Brief"], "2026-11-26")
    assert ok_tls is True
    assert ("init", "smtp.office365.com", 587) in events
    assert ("starttls",) in events
    sent_tls = [item[1] for item in events if item[0] == "send"][0]
    assert sent_tls["To"] == "equipo@empresa.com, finanzas@empresa.com"


def test_generate_interactive_dashboard_includes_explanations_and_simulator_help(tmp_path):
    from src.report import generate_interactive_dashboard

    dates = pd.bdate_range("2026-10-01", periods=25)
    df = pd.DataFrame(
        {
            "USD/UYU": np.linspace(39.5, 40.77, 25),
            "USD/BRL": np.linspace(5.5, 5.74, 25),
            "BRL/UYU": np.linspace(7.4, 7.22, 25),
            "USD/ARS": np.linspace(1500.0, 1601.0, 25),
            "UI (BCU)": np.linspace(6.65, 6.7172, 25),
            "DXY": np.linspace(102.0, 103.77, 25),
            "WTI Oil": np.linspace(80.0, 84.87, 25),
            "Gold": np.linspace(3700.0, 3596.5, 25),
            "US 10Y Yield": np.linspace(4.70, 4.85, 25),
        },
        index=dates,
    )
    summary = compute_summary_metrics(df)
    corr = compute_correlations(df, window=20)
    alerts = detect_alerts(summary)
    brief = generate_morning_brief(summary, alerts)

    out_html = tmp_path / "index.html"
    generate_interactive_dashboard(
        df=df,
        summary_df=summary,
        corr_matrix=corr,
        alerts=alerts,
        brief=brief,
        sources={"market": "test"},
        output_path=str(out_html),
    )
    content = out_html.read_text(encoding="utf-8")
    assert 'id="open-sim-help-btn"' in content
    assert 'id="open-guide-btn"' in content
    assert 'id="open-metrics-help-btn"' in content
    assert 'id="help-dialog"' in content
    assert 'id="sim-live-breakdown"' in content
    assert 'id="sim-stress-box"' in content
    assert 'id="kpi-cash"' in content
    assert 'id="kpi-breakeven"' in content
    assert 'id="view-overview"' in content
    assert 'id="view-charts"' in content
    assert 'id="view-simulator"' in content
    assert 'class="kpi-strip"' in content
    assert 'class="r52-track"' in content
    assert "TCR Real (USD" in content
    assert '"spot": 40.77' in content
    assert "Z-Score 1D" in content
    assert "Vol 20D" in content
    assert "Rango 52S" in content
    assert "Fecha;USD/UYU;USD/BRL;" in content
    assert "40,7700" in content
    assert 'new Blob(["\\uFEFF" + CSV_TEXT]' in content
    assert content.count('id="sim-history-chart"') == 1
    assert 'id="reset-sim-btn"' in content
    assert 'id="sim-saved-pill"' in content
    assert 'const SIM_STORAGE_KEY = "macro_sim_profile_v1";' in content
    assert "const SIM_SERIES = " in content
    assert "window.Plotly.react" in content
    assert 'id="print-pdf-btn"' in content
    assert 'id="print-sim-summary"' in content
    assert "@media print" in content
    assert ".table-wrap { overflow: visible !important; }" in content
    assert "window.print()" in content
    assert 'value="1.000.000"' in content
    assert 'id="fix-c-sum-btn"' in content
    assert 'id="fix-r-sum-btn"' in content
    assert 'id="c-uyu"' in content
    assert "En UYU (ajustan por UI)" in content
    assert "Locales (UYU / UI)" not in content
    assert "Insumos Brasil" in content
    assert 'id="brasil-info-btn"' in content
    assert 'id="brasil-info-box"' in content


def test_alerts_card_renders_all_active_alerts_matching_counter():
    from src.dashboard_web import _build_brief_and_alerts_html

    fake_alerts = [
        {"severity": "high" if i < 4 else "medium", "asset": f"A{i}", "title": f"Alert {i}", "detail": "D", "action": "Act"}
        for i in range(9)
    ] + [{"severity": "info", "asset": "USD vs UI", "title": "Info note", "detail": "D", "action": "Act"}]

    rendered = _build_brief_and_alerts_html(["Resumen"], fake_alerts)
    assert "9 activas" in rendered
    assert "Ver 6 alerta(s) adicional(es)" in rendered
    assert "Alert 8" in rendered
    assert "Info note" not in rendered


def test_modular_imports_and_backward_compatibility():
    from src import analyze, charts_static, dashboard_web, extract, notify, report

    assert report.generate_chart is charts_static.generate_chart
    assert report.generate_interactive_dashboard is dashboard_web.generate_interactive_dashboard
    assert report.send_optional_alerts is notify.send_optional_alerts
    assert analyze.format_email_report is notify.format_email_report
    assert analyze.build_weekly_summary is notify.build_weekly_summary
    assert hasattr(extract, "filter_business_days")
