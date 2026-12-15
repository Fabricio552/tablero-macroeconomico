from email.message import EmailMessage
from email.utils import make_msgid
import html
import os
import re
import smtplib
import ssl
import pandas as pd
import requests


DEFAULT_DASHBOARD_URL = "https://fabricio552.github.io/tablero-macroeconomico/"
TWILIO_SANDBOX_WHATSAPP_FROM = "whatsapp:+14155238886"


def _strip_markdown(text: str) -> str:
    return text.replace("**", "").replace("`", "")


def _resolve_dashboard_url(explicit_url: str | None = None) -> str:
    if explicit_url and explicit_url.strip():
        return explicit_url.strip()
    env_url = os.environ.get("DASHBOARD_URL", "").strip()
    if env_url:
        return env_url
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if "/" in gh_repo:
        owner, repo = gh_repo.split("/", 1)
        return f"https://{owner.lower()}.github.io/{repo}/"
    return DEFAULT_DASHBOARD_URL


def _normalize_whatsapp_address(raw_value: str) -> str:
    value = raw_value.strip()
    if not value:
        return ""
    if value.lower().startswith("whatsapp:"):
        suffix = value.split(":", 1)[1].strip()
        return f"whatsapp:{suffix}"
    if not value.startswith("+"):
        value = f"+{value}"
    return f"whatsapp:{value}"


def format_whatsapp_report(
    alerts: list[dict[str, str]],
    brief: list[str],
    date_str: str,
    summary_df: pd.DataFrame | None = None,
    dashboard_url: str | None = None,
    max_chars: int = 1550,
) -> str:
    """Build a concise WhatsApp-ready daily macro report within provider length limits."""
    resolved_url = _resolve_dashboard_url(dashboard_url)
    actionable = [a for a in alerts if a["severity"] in ("high", "medium")]

    header = [f"🌎 *Monitor Macro UY/LatAm — {date_str}*", ""]

    if actionable:
        alert_lines = [f"🚨 *Alertas del día ({len(actionable)}):*"]
        for a in actionable[:3]:
            icon = "🔴" if a["severity"] == "high" else "🟠"
            alert_lines.append(f"{icon} {a['title']} — {a['detail']}")
        if len(actionable) > 3:
            alert_lines.append(f"• ... y {len(actionable) - 3} alerta(s) más en el tablero.")
    else:
        alert_lines = ["🟢 *Sin alertas críticas hoy:* variables dentro de rangos normales."]

    quotes_lines: list[str] = []
    if summary_df is not None and not summary_df.empty and "Activo" in summary_df.columns:
        by_name = summary_df.set_index("Activo")
        key_assets = ["USD/UYU", "BRL/UYU", "UI (BCU)", "DXY", "USD/BRL"]
        picked = [asset for asset in key_assets if asset in by_name.index]
        if picked:
            quotes_lines.append("💱 *Cierres clave:*")
            for asset in picked:
                row = by_name.loc[asset]
                if asset == "UI (BCU)":
                    quotes_lines.append(f"• UI (BCU): *{float(row['Último']):.4f}* ({row['YTD']} YTD)")
                else:
                    pos_suffix = f" | 52S: {row['pos_52w_pct']:.0f}%" if asset in ("USD/UYU", "BRL/UYU") else ""
                    quotes_lines.append(
                        f"• {asset}: *{row['Último']}* ({row['Var 1D']} 1D | {row['YTD']} YTD{pos_suffix})"
                    )

    brief_lines: list[str] = []
    clean_brief = [_strip_markdown(b) for b in brief if not b.strip().startswith("**Alertas activas")]
    if quotes_lines:
        clean_brief = [
            b for b in clean_brief
            if not b.startswith("Frente cambiario UY/")
        ]
    if clean_brief:
        brief_lines.append("📝 *Lectura ejecutiva:*")
        for b in clean_brief[:2]:
            brief_lines.append(f"• {b}")

    footer = [f"📊 *Tablero y simulador:*\n{resolved_url}"]

    sections = [
        "\n".join(header + alert_lines),
        "\n".join(quotes_lines) if quotes_lines else "",
        "\n".join(brief_lines) if brief_lines else "",
        "\n".join(footer),
    ]
    message = "\n\n".join(sec for sec in sections if sec)

    if len(message) > max_chars and brief_lines:
        sections[2] = ""
        message = "\n\n".join(sec for sec in sections if sec)

    if len(message) > max_chars:
        budget = max_chars - len(sections[3]) - 5
        head_body = "\n\n".join(sec for sec in sections[:2] if sec)
        message = f"{head_body[:max(budget, 80)].rstrip()}...\n\n{sections[3]}"

    return message


def _send_twilio_whatsapp(message: str) -> bool:
    sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
    token = os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
    to_raw = os.environ.get("TWILIO_WHATSAPP_TO", "").strip()
    if not (sid and token and to_raw):
        return False

    from_raw = os.environ.get("TWILIO_WHATSAPP_FROM", "").strip() or TWILIO_SANDBOX_WHATSAPP_FROM
    from_addr = _normalize_whatsapp_address(from_raw)
    recipients = [_normalize_whatsapp_address(item) for item in to_raw.split(",") if item.strip()]

    sent_any = False
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    for to_addr in recipients:
        try:
            resp = requests.post(
                url,
                auth=(sid, token),
                data={"From": from_addr, "To": to_addr, "Body": message},
                timeout=10,
            )
            resp.raise_for_status()
            sent_any = True
            print(f"[INFO] Reporte diario enviado por Twilio WhatsApp a {to_addr}.")
        except Exception as exc:
            print(f"[WARN] No se pudo enviar WhatsApp vía Twilio a {to_addr}: {exc}")
    return sent_any


def _build_whatsapp_webhook_payload(
    webhook_url: str,
    message: str,
    date_str: str,
    actionable: list[dict[str, str]],
    dashboard_url: str,
    target: str = "",
) -> dict[str, object]:
    if "sendtext" in webhook_url.lower():
        payload: dict[str, object] = {"text": message}
        if target:
            payload["number"] = target
        return payload

    payload = {
        "text": message,
        "message": message,
        "body": message,
        "date": date_str,
        "alerts_count": len(actionable),
        "has_critical_alerts": bool(actionable),
        "alerts": actionable[:5],
        "dashboard_url": dashboard_url,
    }
    if target:
        payload["number"] = target
        payload["to"] = target
    return payload


def _send_whatsapp_webhook(
    message: str,
    date_str: str,
    actionable: list[dict[str, str]],
    dashboard_url: str,
) -> bool:
    webhook_url = os.environ.get("WHATSAPP_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return False

    token = os.environ.get("WHATSAPP_WEBHOOK_TOKEN", "").strip()
    to_raw = os.environ.get("WHATSAPP_WEBHOOK_TO", "").strip()
    targets = [item.strip() for item in to_raw.split(",") if item.strip()] or [""]

    headers = {"Content-Type": "application/json"}
    if token:
        headers["apikey"] = token
        headers["Authorization"] = f"Bearer {token}"

    sent_any = False
    for target in targets:
        payload = _build_whatsapp_webhook_payload(
            webhook_url=webhook_url,
            message=message,
            date_str=date_str,
            actionable=actionable,
            dashboard_url=dashboard_url,
            target=target,
        )
        try:
            resp = requests.post(webhook_url, json=payload, headers=headers, timeout=10)
            resp.raise_for_status()
            sent_any = True
            label = target or "webhook configurado"
            print(f"[INFO] Reporte diario enviado vía WhatsApp Webhook ({label}).")
        except Exception as exc:
            print(f"[WARN] No se pudo enviar WhatsApp vía Webhook: {exc}")
    return sent_any


def _send_callmebot_whatsapp(message: str) -> bool:
    phone_raw = os.environ.get("CALLMEBOT_PHONE", "").strip()
    apikey = os.environ.get("CALLMEBOT_APIKEY", "").strip()
    if not (phone_raw and apikey):
        return False

    clean_phone = "".join(ch for ch in phone_raw if ch.isdigit() or ch == "+")
    if not clean_phone:
        return False

    try:
        resp = requests.get(
            "https://api.callmebot.com/whatsapp.php",
            params={"phone": clean_phone, "text": message, "apikey": apikey},
            timeout=15,
        )
        resp.raise_for_status()
        print("[INFO] Reporte diario enviado por CallMeBot WhatsApp.")
        return True
    except Exception as exc:
        print(f"[WARN] No se pudo enviar WhatsApp vía CallMeBot: {exc}")
        return False


def _markdown_to_html(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`(.+?)`", r"<code>\1</code>", escaped)
    return escaped


def build_weekly_summary(
    summary_df: pd.DataFrame | None,
    date_str: str,
) -> dict[str, object] | None:
    """Build a Friday-only weekly wrap-up (Mon–Fri winners/losers, FX vs UI weekly gap, US 10Y bps)."""
    if summary_df is None or summary_df.empty or "Activo" not in summary_df.columns:
        return None
    try:
        ts = pd.Timestamp(date_str)
    except (TypeError, ValueError):
        return None
    if ts.day_of_week != 4:
        return None

    bullets: list[str] = []
    market_rows = summary_df[(~summary_df["is_rate"]) & (~summary_df["is_index"])].copy()
    top_gainer = None
    top_loser = None
    if not market_rows.empty:
        sorted_wk = market_rows.sort_values("var_5d_num", ascending=False)
        best = sorted_wk.iloc[0]
        worst = sorted_wk.iloc[-1]
        top_gainer = (str(best["Activo"]), float(best["var_5d_num"]))
        top_loser = (str(worst["Activo"]), float(worst["var_5d_num"]))
        bullets.append(
            f"**Movimientos de la semana (5D):** mayor suba en **{best['Activo']}** ({best['Var 5D']}), "
            f"mayor baja en **{worst['Activo']}** ({worst['Var 5D']})."
        )

    by_name = summary_df.set_index("Activo")
    fx_ui_weekly_gap: float | None = None
    if "USD/UYU" in by_name.index and "UI (BCU)" in by_name.index:
        usd_5d = float(by_name.loc["USD/UYU", "var_5d_num"])
        ui_5d = float(by_name.loc["UI (BCU)", "var_5d_num"])
        fx_ui_weekly_gap = round(usd_5d - ui_5d, 2)
        brl_part = ""
        if "BRL/UYU" in by_name.index:
            brl_part = f" | `BRL/UYU` **{by_name.loc['BRL/UYU', 'Var 5D']}**"
        trend_txt = "ganó terreno real frente a la UI" if fx_ui_weekly_gap >= 0 else "perdió terreno real frente a la UI"
        bullets.append(
            f"**Cierre semanal UY/Brasil:** `USD/UYU` **{usd_5d:+.2f}%** vs. `UI (BCU)` **{ui_5d:+.2f}%** "
            f"(brecha semanal **{fx_ui_weekly_gap:+.2f} p.p.**, el dólar {trend_txt}){brl_part}."
        )

    if "US 10Y Yield" in by_name.index:
        r = by_name.loc["US 10Y Yield"]
        bullets.append(
            f"**Costo financiero global (5D):** Tasa US 10Y cerró en **{float(r['Último']):.2f}%** "
            f"({r['Var 5D']} en la semana | {r['YTD']} YTD)."
        )

    if not bullets:
        return None
    return {
        "headline": f"Balance de la semana (cierre viernes {date_str})",
        "bullets": bullets,
        "top_gainer": top_gainer,
        "top_loser": top_loser,
        "fx_ui_weekly_gap": fx_ui_weekly_gap,
    }


def format_email_report(
    alerts: list[dict[str, str]],
    brief: list[str],
    date_str: str,
    summary_df: pd.DataFrame | None = None,
    dashboard_url: str | None = None,
    chart_cid: str | None = None,
) -> tuple[str, str, str]:
    """Build (subject, plain_text, html_body) for daily executive macro email delivery (with Friday weekly edition)."""
    resolved_url = _resolve_dashboard_url(dashboard_url)
    actionable = [a for a in alerts if a["severity"] in ("high", "medium")]
    weekly = build_weekly_summary(summary_df, date_str)

    if weekly:
        if actionable:
            subject = f"📅 [CIERRE SEMANAL · ALERTA] Monitor Macro UY/LatAm — {date_str} ({len(actionable)} alertas)"
        else:
            subject = f"📅 [CIERRE SEMANAL] Monitor Macro UY/LatAm — Semana al {date_str}"
    elif actionable:
        subject = f"🚨 [ALERTA] Monitor Macro UY/LatAm — {date_str} ({len(actionable)} alertas)"
    else:
        subject = f"📊 Monitor Macro UY/LatAm — Cierre {date_str}"

    plain_text = format_whatsapp_report(
        alerts=alerts,
        brief=brief,
        date_str=date_str,
        summary_df=summary_df,
        dashboard_url=resolved_url,
        max_chars=4000,
    ).replace("*", "")
    if weekly:
        wk_plain = "\n".join(f"• {_strip_markdown(b)}" for b in weekly["bullets"])
        plain_text = f"BALANCE DE LA SEMANA ({date_str}):\n{wk_plain}\n\n{plain_text}"

    badge_colors = {
        "high": ("#fef2f2", "#fecaca", "#b91c1c"),
        "medium": ("#fffbeb", "#fde68a", "#b45309"),
        "info": ("#f0fdf4", "#bbf7d0", "#15803d"),
    }
    alert_cards = []
    for a in alerts[:6]:
        sev = a.get("severity", "info")
        bg, brd, clr = badge_colors.get(sev, badge_colors["info"])
        alert_cards.append(
            f"<div style='background:{bg};border-left:4px solid {brd};padding:10px 12px;margin-bottom:8px;border-radius:6px;'>"
            f"<div style='font-weight:700;color:{clr};font-size:13px;'>[{html.escape(sev.upper())}] {html.escape(a['title'])}</div>"
            f"<div style='color:#334155;font-size:13px;margin-top:2px;'>{html.escape(a['detail'])}</div>"
            f"<div style='color:#475569;font-size:12px;margin-top:3px;'><em>Acción:</em> {html.escape(a['action'])}</div>"
            f"</div>"
        )

    brief_html = "".join(
        f"<li style='margin-bottom:6px;line-height:1.45;'>{_markdown_to_html(item)}</li>"
        for item in brief
    )

    weekly_html = ""
    if weekly:
        wk_items = "".join(
            f"<li style='margin-bottom:5px;line-height:1.45;'>{_markdown_to_html(item)}</li>"
            for item in weekly["bullets"]
        )
        weekly_html = (
            "<div style='background:#f8fafc;border:1px solid #cbd5e1;border-left:4px solid #2563eb;"
            "border-radius:8px;padding:12px 14px;margin:16px 0 6px;'>"
            f"<div style='font-weight:700;color:#0f172a;font-size:14px;margin-bottom:6px;'>📅 {html.escape(str(weekly['headline']))}</div>"
            f"<ul style='margin:0;padding-left:18px;font-size:13px;color:#1e293b;'>{wk_items}</ul>"
            "</div>"
        )

    table_html = ""
    if summary_df is not None and not summary_df.empty:
        rows_html = []
        for _, row in summary_df.iterrows():
            activo = str(row.get("Activo", ""))
            dec = int(row.get("decimals", 4 if activo == "UI (BCU)" else 2))
            ultimo_raw = row.get("Último", "")
            try:
                ultimo_txt = f"{float(ultimo_raw):.4f}" if dec == 4 else f"{float(ultimo_raw):g}"
            except (TypeError, ValueError):
                ultimo_txt = str(ultimo_raw)

            v1 = float(row.get("var_1d_num", 0.0) or 0.0)
            vy = float(row.get("var_ytd_num", 0.0) or 0.0)
            z1 = float(row.get("z_score_1d", 0.0) or 0.0)
            c1 = "#1d4ed8" if v1 > 0 else ("#b91c1c" if v1 < 0 else "#334155")
            cy = "#1d4ed8" if vy > 0 else ("#b91c1c" if vy < 0 else "#334155")
            cz = "#b45309;font-weight:700" if abs(z1) >= 2.0 else "#475569"

            rows_html.append(
                "<tr style='border-bottom:1px solid #e2e8f0;'>"
                f"<td style='padding:7px 8px;font-weight:600;color:#0f172a;'>{html.escape(activo)}</td>"
                f"<td style='padding:7px 8px;text-align:right;font-weight:600;'>{html.escape(ultimo_txt)}</td>"
                f"<td style='padding:7px 8px;text-align:right;color:{c1};font-weight:600;'>{html.escape(str(row.get('Var 1D', '-')))}</td>"
                f"<td style='padding:7px 8px;text-align:right;'>{html.escape(str(row.get('Var 5D', '-')))}</td>"
                f"<td style='padding:7px 8px;text-align:right;color:{cy};font-weight:600;'>{html.escape(str(row.get('YTD', '-')))}</td>"
                f"<td style='padding:7px 8px;text-align:right;color:{cz};'>{html.escape(str(row.get('Z-Score 1D', '-')))}</td>"
                f"<td style='padding:7px 8px;text-align:right;color:#475569;'>{html.escape(str(row.get('Rango 52S', '-')))}</td>"
                "</tr>"
            )
        table_html = (
            "<h3 style='margin:20px 0 8px;font-size:15px;color:#0f172a;'>📊 Resumen Ejecutivo de Mercado</h3>"
            "<div style='overflow-x:auto;'>"
            "<table style='width:100%;border-collapse:collapse;font-size:12.5px;'>"
            "<thead><tr style='background:#0f172a;color:#ffffff;'>"
            "<th style='padding:8px;text-align:left;'>Activo</th>"
            "<th style='padding:8px;text-align:right;'>Último</th>"
            "<th style='padding:8px;text-align:right;'>Var 1D</th>"
            "<th style='padding:8px;text-align:right;'>Var 5D</th>"
            "<th style='padding:8px;text-align:right;'>YTD</th>"
            "<th style='padding:8px;text-align:right;'>Z-Score</th>"
            "<th style='padding:8px;text-align:right;'>Rango 52S</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody>"
            "</table></div>"
        )

    chart_html = ""
    if chart_cid:
        chart_html = (
            "<h3 style='margin:20px 0 8px;font-size:15px;color:#0f172a;'>📈 Tablero Ejecutivo (4 Vistas)</h3>"
            f"<img src='cid:{html.escape(chart_cid)}' alt='Tablero Macroeconómico' "
            "style='width:100%;max-width:700px;height:auto;border:1px solid #e2e8f0;border-radius:8px;display:block;' />"
        )

    html_body = f"""<!DOCTYPE html>
<html lang="es">
<body style="margin:0;padding:16px;background:#f8fafc;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#0f172a;">
  <div style="max-width:740px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;overflow:hidden;">
    <div style="background:#0f172a;color:#ffffff;padding:18px 20px;">
      <div style="font-size:18px;font-weight:700;">🌎 Monitor Macroeconómico V2 — Uruguay / LatAm</div>
      <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">Cierre al {html.escape(date_str)} • Datos Yahoo Finance + BCU (UI y BRL/UYU)</div>
      <div style="margin-top:12px;">
        <a href="{html.escape(resolved_url)}" style="display:inline-block;background:#2563eb;color:#ffffff;text-decoration:none;font-weight:600;font-size:13px;padding:8px 14px;border-radius:6px;">Abrir Tablero Interactivo y Simulador →</a>
      </div>
    </div>
    <div style="padding:18px 20px;">
      <h3 style="margin:0 0 10px;font-size:15px;color:#0f172a;">🚨 Radar de Alertas del Día</h3>
      {''.join(alert_cards)}
      {weekly_html}
      <h3 style="margin:18px 0 8px;font-size:15px;color:#0f172a;">📝 Morning Brief Ejecutivo</h3>
      <ul style="margin:0;padding-left:18px;font-size:13.5px;color:#1e293b;">{brief_html}</ul>
      {table_html}
      {chart_html}
      <p style="margin:20px 0 0;font-size:11.5px;color:#64748b;border-top:1px solid #e2e8f0;padding-top:10px;">
        Envío automático diario (Lun–Vie). Datos oficiales BCU vía datosUruguay.com (CC-BY-4.0).
      </p>
    </div>
  </div>
</body>
</html>"""
    return subject, plain_text, html_body


def _send_email_report(
    alerts: list[dict[str, str]],
    brief: list[str],
    date_str: str,
    summary_df: pd.DataFrame | None = None,
    dashboard_url: str | None = None,
    chart_path: str | None = None,
) -> bool:
    email_from = os.environ.get("EMAIL_FROM", "").strip()
    email_password = os.environ.get("EMAIL_PASSWORD", "").strip()
    if not (email_from and email_password):
        return False

    to_raw = os.environ.get("EMAIL_TO", "").strip() or email_from
    recipients = [item.strip() for item in to_raw.split(",") if item.strip()]
    if not recipients:
        return False

    smtp_host = os.environ.get("EMAIL_SMTP_HOST", "").strip() or "smtp.gmail.com"
    port_raw = os.environ.get("EMAIL_SMTP_PORT", "").strip() or "465"
    try:
        smtp_port = int(port_raw)
    except ValueError:
        smtp_port = 465

    if smtp_host.lower() == "smtp.gmail.com" and " " in email_password and len(email_password.replace(" ", "")) == 16:
        email_password = email_password.replace(" ", "")

    has_chart = bool(chart_path and os.path.isfile(chart_path))
    raw_cid = make_msgid(domain="tablero.local") if has_chart else None
    clean_cid = raw_cid.strip("<>") if raw_cid else None

    subject, plain_text, html_body = format_email_report(
        alerts=alerts,
        brief=brief,
        date_str=date_str,
        summary_df=summary_df,
        dashboard_url=dashboard_url,
        chart_cid=clean_cid,
    )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = email_from
    msg["To"] = ", ".join(recipients)
    msg.set_content(plain_text)
    msg.add_alternative(html_body, subtype="html")

    if has_chart and raw_cid and chart_path:
        with open(chart_path, "rb") as img_file:
            img_bytes = img_file.read()
        html_part = msg.get_payload()[1]
        html_part.add_related(
            img_bytes,
            maintype="image",
            subtype="png",
            cid=raw_cid,
            filename=os.path.basename(chart_path),
        )

    context = ssl.create_default_context()
    try:
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context, timeout=15) as server:
                server.login(email_from, email_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(email_from, email_password)
                server.send_message(msg)
        print(f"[INFO] Reporte diario enviado por Email a {len(recipients)} destinatario(s).")
        return True
    except Exception as exc:
        print(f"[WARN] No se pudo enviar Email: {exc}")
        return False


def send_optional_alerts(
    alerts: list[dict[str, str]],
    brief: list[str],
    date_str: str,
    summary_df: pd.DataFrame | None = None,
    dashboard_url: str | None = None,
    chart_path: str | None = None,
) -> bool:
    """Send daily Email / WhatsApp reports and actionable Slack / Telegram alerts."""
    actionable = [a for a in alerts if a["severity"] in ("high", "medium")]
    resolved_url = _resolve_dashboard_url(dashboard_url)
    sent = False

    # 1) Email (Gmail / SMTP): daily executive report with table, chart & alerts
    if _send_email_report(
        alerts=alerts,
        brief=brief,
        date_str=date_str,
        summary_df=summary_df,
        dashboard_url=resolved_url,
        chart_path=chart_path,
    ):
        sent = True

    # 2) Slack & Telegram: actionable alerts only (HIGH / MEDIUM)
    if actionable:
        lines = [f"📊 Monitor Macro UY/LatAm — {date_str}", ""]
        for a in actionable[:5]:
            icon = "🔴" if a["severity"] == "high" else "🟠"
            lines.append(f"{icon} {a['title']} — {a['detail']}")
        if brief:
            lines.append("")
            lines.append(_strip_markdown(brief[0]))
        alert_msg = "\n".join(lines)

        slack_url = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
        if slack_url:
            try:
                resp = requests.post(slack_url, json={"text": alert_msg}, timeout=10)
                resp.raise_for_status()
                sent = True
            except Exception as exc:
                print(f"[WARN] No se pudo enviar alerta a Slack: {exc}")

        tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        tg_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
        if tg_token and tg_chat:
            try:
                resp = requests.post(
                    f"https://api.telegram.org/bot{tg_token}/sendMessage",
                    json={"chat_id": tg_chat, "text": alert_msg},
                    timeout=10,
                )
                resp.raise_for_status()
                sent = True
            except Exception as exc:
                print(f"[WARN] No se pudo enviar alerta a Telegram: {exc}")

    # 3) WhatsApp (CallMeBot / Twilio / External Webhook): daily weekday brief + alerts
    has_callmebot = bool(
        os.environ.get("CALLMEBOT_PHONE", "").strip()
        and os.environ.get("CALLMEBOT_APIKEY", "").strip()
    )
    has_twilio = bool(
        os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
        and os.environ.get("TWILIO_AUTH_TOKEN", "").strip()
        and os.environ.get("TWILIO_WHATSAPP_TO", "").strip()
    )
    has_wa_webhook = bool(os.environ.get("WHATSAPP_WEBHOOK_URL", "").strip())

    if has_callmebot or has_twilio or has_wa_webhook:
        wa_msg = format_whatsapp_report(
            alerts=alerts,
            brief=brief,
            date_str=date_str,
            summary_df=summary_df,
            dashboard_url=resolved_url,
        )
        if has_callmebot:
            cmb_msg = (
                wa_msg
                if len(wa_msg) <= 1150
                else format_whatsapp_report(
                    alerts=alerts,
                    brief=brief,
                    date_str=date_str,
                    summary_df=summary_df,
                    dashboard_url=resolved_url,
                    max_chars=1150,
                )
            )
            if _send_callmebot_whatsapp(cmb_msg):
                sent = True
        if has_twilio and _send_twilio_whatsapp(wa_msg):
            sent = True
        if has_wa_webhook and _send_whatsapp_webhook(wa_msg, date_str, actionable, resolved_url):
            sent = True

    return sent
