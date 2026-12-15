import html
import json
import os
import re
from datetime import datetime, timezone
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns

try:
    from analyze import (
        compute_correlations,
        compute_summary_metrics,
        detect_alerts,
        format_markdown_summary,
        generate_morning_brief,
        save_history_snapshot,
        send_optional_alerts,
    )
    from extract import (
        ASSET_METADATA,
        COMMODITY_ASSETS,
        FX_ASSETS,
        fetch_macro_bundle,
    )
except ImportError:
    from src.analyze import (
        compute_correlations,
        compute_summary_metrics,
        detect_alerts,
        format_markdown_summary,
        generate_morning_brief,
        save_history_snapshot,
        send_optional_alerts,
    )
    from src.extract import (
        ASSET_METADATA,
        COMMODITY_ASSETS,
        FX_ASSETS,
        fetch_macro_bundle,
    )

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_IMG = os.path.join(BASE_DIR, "output", "macro_dashboard.png")
OUTPUT_HTML = os.path.join(BASE_DIR, "docs", "index.html")
HISTORY_CSV = os.path.join(BASE_DIR, "data", "macro_history.csv")
README_PATH = os.path.join(BASE_DIR, "README.md")

FX_STYLES = {
    "USD/UYU": {"color": "#1d4ed8", "ls": "-", "dash": "solid", "lw": 2.3, "label": "USD/UYU"},
    "USD/BRL": {"color": "#d97706", "ls": "-", "dash": "solid", "lw": 1.9, "label": "USD/BRL"},
    "BRL/UYU": {"color": "#0891b2", "ls": "-", "dash": "solid", "lw": 2.0, "label": "BRL/UYU (UYU/Real)"},
    "USD/ARS": {"color": "#4d7c0f", "ls": "-", "dash": "solid", "lw": 1.8, "label": "USD/ARS (Oficial)"},
    "UI (BCU)": {"color": "#64748b", "ls": ":", "dash": "dot", "lw": 2.0, "label": "UI BCU (Inflación)"},
    "DXY": {"color": "#db2777", "ls": "-", "dash": "solid", "lw": 2.5, "label": "DXY (Global)"},
}

DRIVER_STYLES = {
    "WTI Oil": {"color": "#dc2626", "ls": "-", "dash": "solid", "lw": 2.1, "label": "WTI Oil (% acum.)"},
    "Gold": {"color": "#ca8a04", "ls": "-", "dash": "solid", "lw": 2.1, "label": "Gold (% acum.)"},
    "US 10Y Yield": {"color": "#7c3aed", "ls": "-", "dash": "solid", "lw": 2.2, "label": "US 10Y Yield (%)"},
}


def _place_end_labels(ax, x_pos, entries: list[tuple[float, str, str]]) -> None:
    """Place direct right-side labels without vertical overlap."""
    if not entries:
        return
    ymin, ymax = ax.get_ylim()
    span = max(ymax - ymin, 1e-6)
    min_sep = min(span * 0.085, span / (len(entries) + 1.5))

    sorted_entries = sorted(entries, key=lambda item: item[0])
    placed_y: list[float] = []
    for raw_y, _, _ in sorted_entries:
        y = raw_y
        if placed_y and (y - placed_y[-1]) < min_sep:
            y = placed_y[-1] + min_sep
        placed_y.append(y)

    if placed_y[-1] > ymax - span * 0.04:
        shift = placed_y[-1] - (ymax - span * 0.04)
        placed_y = [y - shift for y in placed_y]

    for (_, label, color), y_lbl in zip(sorted_entries, placed_y):
        ax.annotate(
            label,
            xy=(x_pos, y_lbl),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            ha="left",
            fontsize=8.2,
            fontweight="bold",
            color=color,
        )


def _markdown_inline_to_html(text: str) -> str:
    """Safely convert simple **bold** and `code` markers into HTML."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`(.+?)`", r"<code>\1</code>", escaped)
    return escaped


def generate_chart(
    df: pd.DataFrame,
    summary_df: pd.DataFrame,
    corr_matrix: pd.DataFrame,
    output_path: str = OUTPUT_IMG,
) -> None:
    """Generate a 4-panel executive static dashboard for GitHub README and LinkedIn."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(16.5, 10.8),
        gridspec_kw={"hspace": 0.36, "wspace": 0.25},
    )
    ax_fx, ax_drv = axes[0, 0], axes[0, 1]
    ax_bar, ax_corr = axes[1, 0], axes[1, 1]

    last_date = df.index.max()
    date_span = last_date - df.index.min()

    # 1) Panel FX, BRL/UYU, UI (BCU) vs DXY (% acumulado 1A)
    fx_panel_cols = [c for c in [*FX_ASSETS, "UI (BCU)"] if c in df.columns]
    fx_pct = (df[fx_panel_cols] / df[fx_panel_cols].iloc[0] - 1.0) * 100.0
    end_labels_fx = []
    for col in fx_panel_cols:
        st = FX_STYLES[col]
        ax_fx.plot(
            fx_pct.index,
            fx_pct[col],
            color=st["color"],
            linestyle=st["ls"],
            linewidth=st["lw"],
            label=st["label"],
        )
        end_val = float(fx_pct[col].iloc[-1])
        end_labels_fx.append((end_val, f"{col} {end_val:+.1f}%", st["color"]))

    ax_fx.axhline(0, color="#9ca3af", linestyle=":", linewidth=1.1)
    ax_fx.set_title("1. Presión Cambiaria, BRL/UYU y UI BCU (% Acum. 1A)", fontweight="bold", fontsize=11.5, pad=10)
    ax_fx.set_ylabel("Variación acumulada (%)")
    ax_fx.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_fx.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax_fx.set_xlim(df.index.min(), last_date + pd.Timedelta(days=max(int(date_span.days * 0.25), 26)))
    last_num = mdates.date2num(last_date)
    ax_fx.set_xticks([t for t in ax_fx.get_xticks() if mdates.date2num(df.index.min()) <= t <= last_num])
    ax_fx.legend(loc="upper left", ncol=2, frameon=True, facecolor="white", framealpha=0.92, fontsize=8.0)
    _place_end_labels(ax_fx, last_date, end_labels_fx)

    # 2) Panel Drivers Globales: Commodities (% acum) + US 10Y Yield (%)
    comm_cols = [c for c in COMMODITY_ASSETS if c in df.columns]
    comm_pct = (df[comm_cols] / df[comm_cols].iloc[0] - 1.0) * 100.0
    lines_drv = []
    for col in comm_cols:
        st = DRIVER_STYLES[col]
        (line,) = ax_drv.plot(
            comm_pct.index,
            comm_pct[col],
            color=st["color"],
            linestyle=st["ls"],
            linewidth=st["lw"],
            label=f"{col} ({float(comm_pct[col].iloc[-1]):+.1f}%)",
        )
        lines_drv.append(line)

    ax_drv.axhline(0, color="#9ca3af", linestyle=":", linewidth=1.1)
    ax_drv.set_title("2. Drivers Globales: Commodities (% Acum.) y Tasa US 10Y (%)", fontweight="bold", fontsize=11.5, pad=10)
    ax_drv.set_ylabel("Commodities (% acum. 1A)")
    ax_drv.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_drv.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))

    if "US 10Y Yield" in df.columns:
        ax_rate = ax_drv.twinx()
        st_rate = DRIVER_STYLES["US 10Y Yield"]
        rate_series = df["US 10Y Yield"]
        rate_latest = float(rate_series.iloc[-1])
        rate_bps_1y = (rate_latest - float(rate_series.iloc[0])) * 100.0
        (rate_line,) = ax_rate.plot(
            rate_series.index,
            rate_series,
            color=st_rate["color"],
            linestyle="--",
            linewidth=st_rate["lw"],
            label=f"US 10Y: {rate_latest:.2f}% ({rate_bps_1y:+.0f} bps 1A)",
        )
        lines_drv.append(rate_line)
        ax_rate.set_ylabel("Tasa US 10Y (%)", color=st_rate["color"])
        ax_rate.tick_params(axis="y", colors=st_rate["color"])
        ax_rate.grid(False)

    labels_drv = [l.get_label() for l in lines_drv]
    ax_drv.legend(lines_drv, labels_drv, loc="upper left", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.5)

    # 3) Panel Desempeño YTD (%) y posición en rango 52S
    price_rows = summary_df[~summary_df["is_rate"]].sort_values("var_ytd_num", ascending=True)
    y_vals = price_rows["var_ytd_num"].to_numpy()
    colors_bar = [
        "#64748b" if bool(is_idx) else ("#2563eb" if v >= 0 else "#dc2626")
        for v, is_idx in zip(y_vals, price_rows["is_index"])
    ]
    bars = ax_bar.barh(price_rows["Activo"], y_vals, color=colors_bar, height=0.62, alpha=0.9)
    ax_bar.axvline(0, color="#4b5563", linewidth=1.1)

    max_abs = max(float(np.abs(y_vals).max()) if len(y_vals) else 10.0, 5.0)
    ax_bar.set_xlim(-max_abs * 1.48, max_abs * 1.58)
    ax_bar.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax_bar.set_title("3. Desempeño YTD (%) y Posición en Rango 52S", fontweight="bold", fontsize=11.5, pad=10)
    ax_bar.set_xlabel("Variación Año Corrido (%)")

    for bar, (_, row) in zip(bars, price_rows.iterrows()):
        val = float(row["var_ytd_num"])
        pos = float(row["pos_52w_pct"])
        offset = max_abs * 0.04
        x_txt = val + offset if val >= 0 else val - offset
        ha = "left" if val >= 0 else "right"
        suffix = " [Índice]" if bool(row["is_index"]) else f" [52S: {pos:.0f}%]"
        ax_bar.text(
            x_txt,
            bar.get_y() + bar.get_height() / 2.0,
            f"{val:+.1f}%{suffix}",
            va="center",
            ha=ha,
            fontsize=8.2,
            fontweight="bold",
            color="#1f2937",
        )

    rate_rows = summary_df[summary_df["is_rate"]]
    if not rate_rows.empty:
        r0 = rate_rows.iloc[0]
        ax_bar.text(
            0.98,
            0.04,
            f"US 10Y Yield: {r0['Último']:.2f}%  |  YTD: {r0['YTD']}  |  52S: {r0['pos_52w_pct']:.0f}%",
            transform=ax_bar.transAxes,
            ha="right",
            fontsize=8.3,
            fontweight="bold",
            color="#5b21b6",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f5f3ff", edgecolor="#c4b5fd"),
        )

    # 4) Panel Heatmap triangular inferior de correlaciones
    corr_sub = corr_matrix.iloc[1:, :-1] if len(corr_matrix) > 1 else corr_matrix
    mask = np.triu(np.ones_like(corr_sub, dtype=bool), k=1) if len(corr_matrix) > 1 else None
    sns.heatmap(
        corr_sub,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        linewidths=0.8,
        cbar_kws={"shrink": 0.8, "label": "Correlación (r)"},
        ax=ax_corr,
    )
    ax_corr.set_title("4. Correlación de Cambios Diarios (Últimos 60 Días Hábiles)", fontweight="bold", fontsize=11.5, pad=10)
    ax_corr.set_xlabel("")
    ax_corr.set_ylabel("")
    ax_corr.tick_params(axis="x", rotation=30)
    ax_corr.tick_params(axis="y", rotation=0)

    fig.suptitle(
        "Monitor Macro & Riesgo Cambiario V2 — Uruguay / LatAm & Drivers Globales",
        fontsize=15,
        fontweight="bold",
        y=0.97,
        color="#111827",
    )
    fig.text(
        0.5,
        0.935,
        f"Cierre al {last_date.strftime('%Y-%m-%d')}  •  Precios en % | Tasa US 10Y en bps | Datos locales BCU",
        ha="center",
        fontsize=10,
        color="#4b5563",
    )
    fig.text(
        0.5,
        0.014,
        "Fuentes: Yahoo Finance (yfinance) & BCU vía datosUruguay.com (CC-BY-4.0) • USD/ARS oficial (ARS=X) • UI excluida de correlaciones diarias",
        ha="center",
        fontsize=8.3,
        color="#6b7280",
    )

    plt.savefig(output_path, dpi=250, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _padded_range(values: np.ndarray, pad_frac: float = 0.14, min_pad: float = 1.5) -> list[float]:
    """Compute [min, max] with padding so tick labels never collide at axis corners."""
    vmin = float(np.nanmin(values))
    vmax = float(np.nanmax(values))
    span = max(vmax - vmin, 1e-6)
    pad = max(span * pad_frac, min_pad)
    return [vmin - pad, vmax + pad]


def _is_zero_delta(val: str) -> bool:
    cleaned = val.replace("%", "").replace("bps", "").replace("+", "").replace("-", "").strip()
    try:
        return abs(float(cleaned)) < 1e-9
    except ValueError:
        return False


def _build_kpi_strip_html(summary_df: pd.DataFrame, alerts: list[dict[str, str]]) -> str:
    """Render a compact 5-tile executive KPI strip for 5-second scanning."""
    by_name = summary_df.set_index("Activo") if not summary_df.empty else pd.DataFrame()
    tiles: list[str] = []

    def _delta_cls(val_str: str) -> str:
        if _is_zero_delta(val_str):
            return "neu"
        return "pos" if val_str.startswith("+") else ("neg" if val_str.startswith("-") else "neu")

    if "USD/UYU" in by_name.index:
        r = by_name.loc["USD/UYU"]
        tiles.append(
            '<div class="kpi-tile">'
            '<div class="kt-lbl">USD / UYU</div>'
            f'<div class="kt-val">{r["Último"]:.2f}</div>'
            f'<div class="kt-meta"><span class="{_delta_cls(str(r["Var 1D"]))}">{html.escape(str(r["Var 1D"]))} 1D</span>'
            f'<span>·</span><span class="{_delta_cls(str(r["YTD"]))}">{html.escape(str(r["YTD"]))} YTD</span></div>'
            "</div>"
        )

    if "BRL/UYU" in by_name.index:
        r = by_name.loc["BRL/UYU"]
        tiles.append(
            '<div class="kpi-tile">'
            '<div class="kt-lbl">BRL / UYU</div>'
            f'<div class="kt-val">{r["Último"]:.2f}</div>'
            f'<div class="kt-meta"><span class="{_delta_cls(str(r["Var 1D"]))}">{html.escape(str(r["Var 1D"]))} 1D</span>'
            f'<span>·</span><span class="{_delta_cls(str(r["YTD"]))}">{html.escape(str(r["YTD"]))} YTD</span></div>'
            "</div>"
        )

    if "UI (BCU)" in by_name.index:
        r = by_name.loc["UI (BCU)"]
        gap_txt = f"{html.escape(str(r['YTD']))} YTD"
        if "USD/UYU" in by_name.index:
            gap = float(by_name.loc["USD/UYU", "var_ytd_num"]) - float(r["var_ytd_num"])
            gap_cls = "pos" if gap > 0 else ("neg" if gap < 0 else "neu")
            gap_txt += f' · <span class="{gap_cls}">Brecha {gap:+.2f} p.p.</span>'
        tiles.append(
            '<div class="kpi-tile">'
            '<div class="kt-lbl">UI (BCU)</div>'
            f'<div class="kt-val">{float(r["Último"]):.4f}</div>'
            f'<div class="kt-meta">{gap_txt}</div>'
            "</div>"
        )

    if "US 10Y Yield" in by_name.index:
        r = by_name.loc["US 10Y Yield"]
        dxy_part = ""
        if "DXY" in by_name.index:
            dx = by_name.loc["DXY"]
            dxy_part = f' · DXY {dx["Último"]:.2f}'
        tiles.append(
            '<div class="kpi-tile">'
            '<div class="kt-lbl">US 10Y / DXY</div>'
            f'<div class="kt-val">{r["Último"]:.2f}%</div>'
            f'<div class="kt-meta"><span class="{_delta_cls(str(r["YTD"]))}">{html.escape(str(r["YTD"]))} YTD</span>{dxy_part}</div>'
            "</div>"
        )

    active = [a for a in alerts if a.get("severity") in ("high", "medium")]
    has_high = any(a.get("severity") == "high" for a in active)
    dot_cls = "dot-high" if has_high else ("dot-med" if active else "dot-ok")
    alert_val = f"{len(active)} activas" if active else "Normal"
    alert_sub = "Revisar desvíos" if active else "Sin desvíos ≥ 2σ"
    tiles.append(
        '<button type="button" class="kpi-tile kpi-tile-btn" id="jump-alerts-btn">'
        '<div class="kt-lbl">Estado alertas</div>'
        f'<div class="kt-val kt-alert"><span class="status-dot {dot_cls}"></span>{alert_val}</div>'
        f'<div class="kt-meta">{alert_sub}</div>'
        "</button>"
    )

    return f'<section class="kpi-strip" aria-label="Indicadores principales">{"".join(tiles)}</section>'


def _build_html_table(summary_df: pd.DataFrame) -> str:
    """Render a minimal fintech executive table with clean text deltas and 52S range bars."""
    disp = format_markdown_summary(summary_df)
    pos_map = dict(zip(summary_df["Activo"], summary_df["pos_52w_pct"])) if "pos_52w_pct" in summary_df.columns else {}
    headers = "".join(
        f'<th class="{"num" if i >= 2 else "txt"}">{html.escape(str(col))}</th>'
        for i, col in enumerate(disp.columns)
    )
    rows_html = []
    for _, row in disp.iterrows():
        asset = str(row["Activo"])
        cells = []
        for i, col in enumerate(disp.columns):
            val = str(row[col])
            esc = html.escape(val)
            if i == 0:
                cells.append(f'<td class="txt fw">{esc}</td>')
            elif i == 1:
                cells.append(f'<td class="txt muted">{esc}</td>')
            elif col in ("Var 1D", "Var 5D", "YTD", "1A"):
                if _is_zero_delta(val):
                    cls = "num neu"
                elif val.startswith("+"):
                    cls = "num pos"
                elif val.startswith("-"):
                    cls = "num neg"
                else:
                    cls = "num"
                cells.append(f'<td class="{cls}">{esc}</td>')
            elif col == "Z-Score 1D":
                is_anom = val != "n/a" and abs(float(val.replace("σ", ""))) >= 2.0
                if is_anom:
                    cells.append(f'<td class="num"><span class="pill-warn">{esc}</span></td>')
                else:
                    cells.append(f'<td class="num muted">{esc}</td>')
            elif col == "Rango 52S":
                pos_pct = max(0.0, min(100.0, float(pos_map.get(asset, 50.0))))
                band_txt = esc.split(" (")[0]
                bar_cls = "r52-fill r52-high" if pos_pct >= 95.0 else "r52-fill"
                cells.append(
                    '<td class="num">'
                    f'<div class="r52"><span class="r52-txt">{band_txt}</span>'
                    f'<span class="r52-track"><span class="{bar_cls}" style="width:{pos_pct:.0f}%"></span></span>'
                    f'<span class="r52-pct">{pos_pct:.0f}%</span></div>'
                    "</td>"
                )
            else:
                cells.append(f'<td class="num">{esc}</td>')
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    return (
        '<div class="table-wrap">'
        "<table>"
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        "</table>"
        "</div>"
    )


def _render_alert_item(a: dict[str, str]) -> str:
    sev = a.get("severity", "info")
    sev_label = {"high": "ALTA", "medium": "MEDIA", "info": "NORMAL"}.get(sev, "NORMAL")
    return (
        f'<div class="alert-item sev-{html.escape(sev)}">'
        f'<div class="alert-top"><span class="badge badge-{html.escape(sev)}">{sev_label}</span>'
        f'<span class="alert-title">{html.escape(a["title"])}</span></div>'
        f'<div class="alert-detail">{html.escape(a["detail"])} · <span>{html.escape(a["action"])}</span></div>'
        "</div>"
    )


def _build_brief_and_alerts_html(brief: list[str], alerts: list[dict[str, str]]) -> str:
    """Render concise Morning Brief and clean minimal alert cards (top 3 visible, rest collapsible)."""
    brief_items = "".join(f"<li>{_markdown_inline_to_html(b)}</li>" for b in brief)
    visible_alerts = "".join(_render_alert_item(a) for a in alerts[:3])
    extra_html = ""
    if len(alerts) > 3:
        extra_items = "".join(_render_alert_item(a) for a in alerts[3:6])
        extra_html = (
            f'<details class="more-alerts">'
            f"<summary>Ver {len(alerts[3:6])} alerta(s) adicional(es)</summary>"
            f'<div class="alert-list" style="margin-top:8px;">{extra_items}</div>'
            "</details>"
        )

    active_count = sum(1 for a in alerts if a.get("severity") in ("high", "medium"))
    badge_txt = f"{active_count} activas" if active_count else "Sin alertas"
    return f"""
    <section class="exec-grid">
      <div class="card">
        <div class="card-head">
          <h2>Lectura del día</h2>
        </div>
        <ul class="brief-list">{brief_items}</ul>
      </div>
      <div class="card" id="alerts-card">
        <div class="card-head">
          <h2>Alertas y desvíos</h2>
          <span class="subtle-pill">{badge_txt}</span>
        </div>
        <div class="alert-list">{visible_alerts}</div>
        {extra_html}
      </div>
    </section>
    """


def _build_simulator_payload(summary_df: pd.DataFrame) -> dict:
    """Build market spot + return lookup for the client-side business margin simulator."""
    by_name = summary_df.set_index("Activo")

    def _get(asset: str) -> dict[str, float]:
        if asset not in by_name.index:
            return {"spot": 0.0, "5d": 0.0, "ytd": 0.0, "1y": 0.0}
        row = by_name.loc[asset]
        return {
            "spot": float(row["Último"]),
            "5d": float(row["var_5d_num"]),
            "ytd": float(row["var_ytd_num"]),
            "1y": float(row["var_1y_num"]),
        }

    return {
        "usd_uyu": _get("USD/UYU"),
        "brl_uyu": _get("BRL/UYU"),
        "ui_bcu": _get("UI (BCU)"),
    }


def _build_excel_csv(df: pd.DataFrame) -> str:
    """Build an Excel-friendly CSV for Uruguay/LatAm locales (';' delimiter, ',' decimals, CRLF)."""
    export_df = df.copy()
    export_df.index = pd.to_datetime(export_df.index).strftime("%Y-%m-%d")
    return export_df.to_csv(
        sep=";",
        decimal=",",
        float_format="%.4f",
        index_label="Fecha",
        lineterminator="\r\n",
    )


def generate_interactive_dashboard(
    df: pd.DataFrame,
    summary_df: pd.DataFrame,
    corr_matrix: pd.DataFrame,
    alerts: list[dict[str, str]],
    brief: list[str],
    sources: dict[str, str],
    output_path: str = OUTPUT_HTML,
) -> None:
    """Generate clean, low-noise interactive Plotly + Stress Test simulator HTML dashboard."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    last_date_str = df.index.max().strftime("%Y-%m-%d")

    range_buttons = [
        dict(count=1, label="1M", step="month", stepmode="backward"),
        dict(count=3, label="3M", step="month", stepmode="backward"),
        dict(count=6, label="6M", step="month", stepmode="backward"),
        dict(count=1, label="YTD", step="year", stepmode="todate"),
        dict(step="all", label="1A"),
    ]
    plot_config = {
        "responsive": True,
        "displaylogo": False,
        "displayModeBar": "hover",
        "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
    }
    chart_font = dict(family="Inter, system-ui, -apple-system, Segoe UI, sans-serif", size=12, color="#0f172a")

    # --- 1) FX + BRL/UYU + UI vs DXY (+ TCR Real USD/UI opcional en leyenda) ---
    fig_fx = go.Figure()
    fx_cols = [c for c in [*FX_ASSETS, "UI (BCU)"] if c in df.columns]
    fx_pct = (df[fx_cols] / df[fx_cols].iloc[0] - 1.0) * 100.0
    for col in fx_cols:
        st = FX_STYLES[col]
        unit = ASSET_METADATA[col]["unit"]
        custom = np.column_stack([df[col].to_numpy(), np.full(len(df), unit)])
        fig_fx.add_trace(
            go.Scatter(
                x=df.index,
                y=fx_pct[col].round(2),
                mode="lines",
                name=st["label"],
                line=dict(color=st["color"], width=st["lw"], dash=st["dash"]),
                customdata=custom,
                hovertemplate=(
                    f"<b>{st['label']}</b>: %{{y:+.2f}}%<br>"
                    "Valor: %{customdata[0]:.3f} %{customdata[1]}<extra></extra>"
                ),
            )
        )
    if "USD/UYU" in df.columns and "UI (BCU)" in df.columns:
        tcr_ratio = df["USD/UYU"] / df["UI (BCU)"]
        tcr_pct = (tcr_ratio / tcr_ratio.iloc[0] - 1.0) * 100.0
        fig_fx.add_trace(
            go.Scatter(
                x=df.index,
                y=tcr_pct.round(2),
                mode="lines",
                name="TCR Real (USD ÷ UI)",
                visible="legendonly",
                line=dict(color="#0f172a", width=2.2, dash="dashdot"),
                customdata=tcr_ratio.round(3),
                hovertemplate=(
                    "<b>TCR Real (USD ÷ UI)</b>: %{y:+.2f}%<br>"
                    "Ratio USD/UI: %{customdata:.3f} (arriba 0% = dólar sobre UI)<extra></extra>"
                ),
            )
        )
    fig_fx.add_hline(y=0, line_dash="dot", line_color="#cbd5e1", line_width=1.1)
    fig_fx.update_layout(
        title=None,
        font=chart_font,
        template="plotly_white",
        height=428,
        margin=dict(t=42, l=56, r=16, b=112),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(
            rangeselector=dict(
                buttons=range_buttons,
                bgcolor="#f8fafc",
                activecolor="#2563eb",
                bordercolor="#e2e8f0",
                borderwidth=1,
                font=dict(size=11),
                y=1.03,
                yanchor="bottom",
            ),
            showgrid=False,
            ticklabelstandoff=6,
            automargin=True,
        ),
        yaxis=dict(
            title=None,
            ticksuffix="%",
            gridcolor="#f1f5f9",
            range=_padded_range(fx_pct.to_numpy(), pad_frac=0.14, min_pad=1.5),
            ticklabelstandoff=6,
            automargin=True,
        ),
    )

    # --- 2) Drivers Globales ---
    fig_drv = make_subplots(specs=[[{"secondary_y": True}]])
    comm_cols = [c for c in COMMODITY_ASSETS if c in df.columns]
    comm_pct = (df[comm_cols] / df[comm_cols].iloc[0] - 1.0) * 100.0
    for col in comm_cols:
        st = DRIVER_STYLES[col]
        unit = ASSET_METADATA[col]["unit"]
        custom = np.column_stack([df[col].to_numpy(), np.full(len(df), unit)])
        fig_drv.add_trace(
            go.Scatter(
                x=df.index,
                y=comm_pct[col].round(2),
                mode="lines",
                name=col,
                line=dict(color=st["color"], width=st["lw"]),
                customdata=custom,
                hovertemplate=(
                    f"<b>{col}</b>: %{{y:+.2f}}%<br>"
                    "Precio: %{customdata[0]:.2f} %{customdata[1]}<extra></extra>"
                ),
            ),
            secondary_y=False,
        )
    if "US 10Y Yield" in df.columns:
        st_r = DRIVER_STYLES["US 10Y Yield"]
        fig_drv.add_trace(
            go.Scatter(
                x=df.index,
                y=df["US 10Y Yield"].round(3),
                mode="lines",
                name="US 10Y (%)",
                line=dict(color=st_r["color"], width=st_r["lw"], dash="dash"),
                hovertemplate="<b>US 10Y Yield</b>: %{y:.2f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_drv.update_yaxes(
            title_text=None,
            ticksuffix="%",
            tickformat=".2f",
            showgrid=False,
            tickfont=dict(color=st_r["color"]),
            range=_padded_range(df["US 10Y Yield"].to_numpy(), pad_frac=0.12, min_pad=0.1),
            ticklabelstandoff=6,
            secondary_y=True,
        )

    fig_drv.add_hline(y=0, line_dash="dot", line_color="#cbd5e1", line_width=1.1, secondary_y=False)
    fig_drv.update_layout(
        title=None,
        font=chart_font,
        template="plotly_white",
        height=428,
        margin=dict(t=42, l=56, r=54, b=112),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(
            rangeselector=dict(
                buttons=range_buttons,
                bgcolor="#f8fafc",
                activecolor="#2563eb",
                bordercolor="#e2e8f0",
                borderwidth=1,
                font=dict(size=11),
                y=1.03,
                yanchor="bottom",
            ),
            showgrid=False,
            ticklabelstandoff=6,
            automargin=True,
        ),
    )
    fig_drv.update_yaxes(
        title_text=None,
        ticksuffix="%",
        gridcolor="#f1f5f9",
        range=_padded_range(comm_pct.to_numpy(), pad_frac=0.14, min_pad=3.0),
        ticklabelstandoff=6,
        automargin=True,
        secondary_y=False,
    )

    # --- 3) Ranking Interactivo por Horizonte + Anomalía Z-Score ---
    fig_bar = go.Figure()
    price_summary = summary_df[~summary_df["is_rate"]].copy()
    horizons = [
        ("YTD", "var_ytd_num", "%"),
        ("5D", "var_5d_num", "%"),
        ("1D", "var_1d_num", "%"),
        ("1A", "var_1y_num", "%"),
        ("52S", "pos_52w_pct", "%"),
        ("Z-Score", "z_score_1d", "σ"),
    ]
    horizon_ranges: list[list[float]] = []
    for idx, (label, col_key, suffix) in enumerate(horizons):
        subset = price_summary[~price_summary["is_index"]].copy() if col_key == "z_score_1d" else price_summary
        ordered = subset.sort_values(col_key, ascending=True)
        vals = ordered[col_key].to_numpy(dtype=float)

        if col_key == "pos_52w_pct":
            colors = ["#0284c7" for _ in vals]
            text_vals = [f"{v:.0f}%" for v in vals]
            x_range = [0.0, 118.0]
        elif col_key == "z_score_1d":
            colors = ["#b91c1c" if abs(v) >= 2.0 else "#64748b" for v in vals]
            text_vals = [f"{v:+.2f}σ" for v in vals]
            vmin = min(-2.5, float(vals.min()))
            vmax = max(2.5, float(vals.max()))
            span = max(vmax - vmin, 4.0)
            x_range = [vmin - span * 0.25, vmax + span * 0.25]
        else:
            colors = [
                "#94a3b8" if bool(is_idx) else ("#2563eb" if v >= 0 else "#dc2626")
                for v, is_idx in zip(vals, ordered["is_index"])
            ]
            text_vals = [f"{v:+.2f}{suffix}" for v in vals]
            vmin = min(0.0, float(vals.min()))
            vmax = max(0.0, float(vals.max()))
            span = max(vmax - vmin, 5.0)
            pad_left = span * 0.34 if vmin < 0 else span * 0.08
            pad_right = span * 0.30 if vmax > 0 else span * 0.08
            x_range = [vmin - pad_left, vmax + pad_right]

        horizon_ranges.append(x_range)
        fig_bar.add_trace(
            go.Bar(
                x=vals,
                y=ordered["Activo"],
                orientation="h",
                name=label,
                visible=(idx == 0),
                showlegend=False,
                marker_color=colors,
                text=text_vals,
                textposition="outside",
                cliponaxis=False,
                customdata=np.column_stack([ordered["Último"], ordered["Rango 52S"]]),
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    f"{label}: <b>%{{x:+.2f}}{suffix}</b><br>"
                    "Último: %{customdata[0]:.3f}<br>"
                    "Rango 52S: %{customdata[1]}<extra></extra>"
                ),
            )
        )

    fig_bar.add_vline(x=0, line_color="#94a3b8", line_width=1.0)
    horizon_buttons = [
        dict(
            label=label,
            method="update",
            args=[
                {"visible": [i == idx for i in range(len(horizons))]},
                {
                    "xaxis.range": horizon_ranges[idx],
                    "xaxis.ticksuffix": horizons[idx][2],
                },
            ],
        )
        for idx, (label, _, _) in enumerate(horizons)
    ]

    rate_rows = summary_df[summary_df["is_rate"]]
    rate_note = ""
    if not rate_rows.empty:
        r0 = rate_rows.iloc[0]
        rate_note = f"US 10Y: {r0['Último']:.2f}% ({r0['YTD']} YTD)"

    fig_bar.update_layout(
        title=None,
        font=chart_font,
        updatemenus=[
            dict(
                type="buttons",
                direction="right",
                active=0,
                x=0.0,
                y=1.04,
                xanchor="left",
                yanchor="bottom",
                bgcolor="#f8fafc",
                bordercolor="#e2e8f0",
                font=dict(size=11),
                buttons=horizon_buttons,
            )
        ],
        template="plotly_white",
        height=396,
        margin=dict(t=48, l=92, r=24, b=38),
        xaxis=dict(range=horizon_ranges[0], ticksuffix="%", gridcolor="#f1f5f9", ticklabelstandoff=6),
        yaxis=dict(ticklabelstandoff=8, automargin=True),
    )

    # --- 4) Heatmap de Correlación ---
    fig_corr = go.Figure(
        data=go.Heatmap(
            z=corr_matrix.values,
            x=list(corr_matrix.columns),
            y=list(corr_matrix.index),
            zmin=-1,
            zmax=1,
            colorscale="RdBu",
            reversescale=True,
            text=corr_matrix.values,
            texttemplate="%{text:.2f}",
            hovertemplate="%{y} vs %{x}<br>Correlación (60 días hábiles): <b>%{z:.2f}</b><extra></extra>",
            colorbar=dict(title="r", thickness=12, len=0.84),
        )
    )
    fig_corr.update_layout(
        title=None,
        font=chart_font,
        template="plotly_white",
        height=396,
        margin=dict(t=16, l=92, r=56, b=72),
        xaxis=dict(tickangle=-30, ticklabelstandoff=6, automargin=True),
        yaxis=dict(autorange="reversed", ticklabelstandoff=8, automargin=True),
    )

    html_kpi_strip = _build_kpi_strip_html(summary_df, alerts)
    html_brief_alerts = _build_brief_and_alerts_html(brief, alerts)
    html_table = _build_html_table(summary_df)
    div_fx = fig_fx.to_html(full_html=False, include_plotlyjs="cdn", config=plot_config)
    div_drv = fig_drv.to_html(full_html=False, include_plotlyjs=False, config=plot_config)
    div_bar = fig_bar.to_html(full_html=False, include_plotlyjs=False, config=plot_config)
    div_corr = fig_corr.to_html(full_html=False, include_plotlyjs=False, config=plot_config)

    sim_payload_json = json.dumps(_build_simulator_payload(summary_df))
    csv_export_text = _build_excel_csv(df)
    csv_payload_json = json.dumps(csv_export_text)
    source_summary = " · ".join(f"{k}: {v}" for k, v in sources.items())

    html_doc = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Monitor Macro — Uruguay / LatAm</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --surface: #ffffff;
      --subtle: #f1f5f9;
      --border: #e2e8f0;
      --ink: #0f172a;
      --muted: #64748b;
      --accent: #2563eb;
      --pos: #1d4ed8;
      --neg: #be123c;
      --ok: #047857;
      --warn: #b45309;
      --warn-bg: #fef3c7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 20px 24px 36px;
      font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
    }}
    main {{
      max-width: 1340px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    button:focus-visible, input:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}
    /* Topbar */
    .topbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      padding: 4px 2px;
    }}
    .brand {{ display: flex; align-items: baseline; flex-wrap: wrap; gap: 10px; }}
    .brand h1 {{ margin: 0; font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; }}
    .date-pill {{
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--muted);
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 3px 9px;
      border-radius: 999px;
    }}
    .top-actions {{ display: flex; gap: 8px; align-items: center; }}
    .btn-ghost {{
      background: var(--surface);
      color: var(--ink);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 12px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-ghost:hover {{ background: var(--subtle); }}
    .btn-dark {{
      background: var(--ink);
      color: #ffffff;
      border: 1px solid var(--ink);
      border-radius: 8px;
      padding: 7px 13px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-dark:hover {{ background: #1e293b; }}
    .link-btn {{
      background: transparent;
      border: none;
      color: var(--accent);
      font-size: 0.82rem;
      font-weight: 600;
      padding: 4px 6px;
      border-radius: 6px;
      cursor: pointer;
    }}
    .link-btn:hover {{ background: #eff6ff; }}

    /* Top 5 KPI Strip */
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 12px;
    }}
    .kpi-tile {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
      text-align: left;
      font-variant-numeric: tabular-nums;
    }}
    .kpi-tile-btn {{
      cursor: pointer;
      font: inherit;
      color: inherit;
      transition: border-color 0.15s ease;
    }}
    .kpi-tile-btn:hover {{ border-color: #94a3b8; }}
    .kt-lbl {{
      font-size: 0.72rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .kt-val {{ font-size: 1.32rem; font-weight: 700; margin: 4px 0 3px; letter-spacing: -0.02em; }}
    .kt-alert {{ display: flex; align-items: center; gap: 8px; }}
    .kt-meta {{ font-size: 0.78rem; color: var(--muted); display: flex; flex-wrap: wrap; gap: 5px; }}
    .pos {{ color: var(--pos); font-weight: 600; }}
    .neg {{ color: var(--neg); font-weight: 600; }}
    .neu {{ color: var(--muted); font-weight: 500; }}
    .status-dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}
    .dot-high {{ background: #dc2626; }}
    .dot-med {{ background: #d97706; }}
    .dot-ok {{ background: #059669; }}

    /* Workspace Tabs */
    .workspace-nav {{
      display: inline-flex;
      align-self: flex-start;
      background: #e2e8f0;
      padding: 3px;
      border-radius: 10px;
      gap: 2px;
    }}
    .nav-tab {{
      background: transparent;
      border: none;
      color: #475569;
      padding: 7px 16px;
      border-radius: 7px;
      font-size: 0.86rem;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .nav-tab:hover {{ color: var(--ink); }}
    .nav-tab.active {{
      background: var(--surface);
      color: var(--ink);
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
    }}
    .nav-count {{
      font-size: 0.72rem;
      color: var(--muted);
      background: var(--subtle);
      padding: 1px 6px;
      border-radius: 999px;
    }}
    .view-panel {{ display: flex; flex-direction: column; gap: 16px; }}
    .view-panel[hidden] {{ display: none; }}

    /* Cards & Grids */
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 14px;
    }}
    .card-head h2 {{
      margin: 0;
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--ink);
      letter-spacing: -0.01em;
    }}
    .subtle-pill {{
      font-size: 0.75rem;
      font-weight: 600;
      color: var(--muted);
      background: var(--subtle);
      padding: 2px 9px;
      border-radius: 999px;
    }}
    .exec-grid {{
      display: grid;
      grid-template-columns: 1.15fr 1fr;
      gap: 16px;
    }}
    .charts-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }}
    .chart-card {{ padding: 14px 16px 12px; overflow: hidden; }}
    .chart-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 6px;
    }}
    .chart-head h3 {{
      margin: 0;
      font-size: 0.94rem;
      font-weight: 700;
      color: var(--ink);
      letter-spacing: -0.01em;
    }}
    .chart-sub {{
      font-size: 0.77rem;
      color: var(--muted);
      font-weight: 500;
    }}

    /* Brief & Minimal Alerts */
    .brief-list {{
      margin: 0;
      padding-left: 16px;
      display: flex;
      flex-direction: column;
      gap: 9px;
      font-size: 0.88rem;
      color: #334155;
    }}
    .brief-list strong {{ color: var(--ink); }}
    .brief-list code {{
      background: var(--subtle);
      padding: 1px 5px;
      border-radius: 4px;
      font-size: 0.85em;
    }}
    .alert-list {{ display: flex; flex-direction: column; gap: 8px; }}
    .alert-item {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--border);
      border-radius: 8px;
      padding: 9px 12px;
      font-size: 0.84rem;
    }}
    .sev-high {{ border-left-color: #dc2626; }}
    .sev-medium {{ border-left-color: #d97706; }}
    .sev-info {{ border-left-color: #059669; }}
    .alert-top {{ display: flex; align-items: center; gap: 8px; margin-bottom: 3px; }}
    .alert-title {{ font-weight: 600; color: var(--ink); }}
    .badge {{
      font-size: 0.68rem;
      font-weight: 700;
      letter-spacing: 0.03em;
      padding: 2px 6px;
      border-radius: 4px;
      flex-shrink: 0;
    }}
    .badge-high {{ background: #fee2e2; color: #b91c1c; }}
    .badge-medium {{ background: #fef3c7; color: #b45309; }}
    .badge-info {{ background: #dcfce7; color: #047857; }}
    .alert-detail {{ color: var(--muted); font-size: 0.81rem; line-height: 1.4; }}
    .more-alerts {{ margin-top: 8px; font-size: 0.82rem; }}
    .more-alerts summary {{ cursor: pointer; color: var(--accent); font-weight: 600; }}

    /* Minimal Fintech Table */
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; font-variant-numeric: tabular-nums; }}
    th {{
      background: #f8fafc;
      color: var(--muted);
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }}
    td {{
      padding: 10px 10px;
      border-bottom: 1px solid #f1f5f9;
      white-space: nowrap;
    }}
    tbody tr:last-child td {{ border-bottom: none; }}
    tbody tr:hover {{ background: #f8fafc; }}
    th.txt, td.txt {{ text-align: left; }}
    th.num, td.num {{ text-align: right; }}
    td.fw {{ font-weight: 600; color: var(--ink); }}
    td.muted {{ color: var(--muted); }}
    .pill-warn {{
      display: inline-block;
      background: var(--warn-bg);
      color: var(--warn);
      font-weight: 700;
      font-size: 0.8rem;
      padding: 2px 7px;
      border-radius: 999px;
    }}
    .r52 {{ display: inline-flex; align-items: center; gap: 7px; justify-content: flex-end; }}
    .r52-txt {{ color: var(--muted); font-size: 0.8rem; }}
    .r52-track {{
      width: 44px;
      height: 5px;
      background: #e2e8f0;
      border-radius: 999px;
      overflow: hidden;
      display: inline-block;
    }}
    .r52-fill {{ display: block; height: 100%; background: #3b82f6; border-radius: 999px; }}
    .r52-high {{ background: #dc2626; }}
    .r52-pct {{ font-size: 0.78rem; font-weight: 600; color: var(--ink); min-width: 32px; text-align: right; }}

    /* Clean Simulator Workspace */
    .sim-controls-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      padding-bottom: 14px;
      margin-bottom: 16px;
      border-bottom: 1px solid #f1f5f9;
    }}
    .seg-group {{ display: inline-flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .seg-lbl {{ font-size: 0.78rem; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
    .seg {{
      display: inline-flex;
      background: var(--subtle);
      padding: 3px;
      border-radius: 8px;
      gap: 2px;
    }}
    .sim-btn, .horizon-btn {{
      background: transparent;
      color: #475569;
      border: none;
      border-radius: 6px;
      padding: 5px 11px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .sim-btn.active, .horizon-btn.active {{
      background: var(--surface);
      color: var(--ink);
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
    }}
    .sim-stress {{
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
      margin-bottom: 16px;
    }}
    .sim-stress[hidden] {{ display: none; }}
    .sim-stress-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
      font-size: 0.82rem;
      font-weight: 600;
      color: var(--ink);
    }}
    .stress-chip {{
      background: var(--surface);
      color: #334155;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 4px 9px;
      font-size: 0.76rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .stress-chip:hover {{ border-color: #94a3b8; color: var(--ink); }}
    .sim-stress-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }}
    .stress-field {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 11px;
      font-size: 0.83rem;
    }}
    .stress-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .stress-field input[type="number"] {{
      width: 82px;
      padding: 4px 7px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      text-align: right;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }}
    .sim-layout {{
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 18px;
      align-items: start;
    }}
    .sim-left {{ display: flex; flex-direction: column; gap: 14px; }}
    .sim-inputs-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
    .sim-group {{
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 13px 14px;
      background: var(--surface);
    }}
    .sim-group h3 {{
      margin: 0 0 10px;
      font-size: 0.8rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .sim-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
      gap: 8px;
      font-size: 0.85rem;
    }}
    .sim-row input[type="number"] {{
      width: 74px;
      padding: 5px 7px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      text-align: right;
      font-variant-numeric: tabular-nums;
    }}
    .sim-note {{ font-size: 0.77rem; color: var(--muted); margin-top: 4px; }}
    .sim-cash-box {{
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 11px 14px;
      background: #f8fafc;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
      font-size: 0.84rem;
    }}
    .sim-cash-box label {{ display: flex; align-items: center; gap: 6px; color: #334155; font-weight: 500; }}
    .sim-cash-box input[type="number"] {{
      width: 112px;
      padding: 5px 7px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      text-align: right;
      background: var(--surface);
      font-variant-numeric: tabular-nums;
    }}
    /* Unified Simulator Result Panel */
    .result-panel {{
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      font-variant-numeric: tabular-nums;
    }}
    .res-pair {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }}
    .res-lbl {{ font-size: 0.75rem; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
    .res-subval {{ font-size: 1.15rem; font-weight: 700; margin-top: 2px; }}
    .res-hero-val {{ font-size: 2rem; font-weight: 800; letter-spacing: -0.03em; margin: 2px 0 4px; line-height: 1.1; }}
    .res-msg {{ font-size: 0.83rem; color: #475569; }}
    .res-cash {{
      padding-top: 12px;
      border-top: 1px solid var(--border);
    }}
    .res-cash-val {{ font-size: 1.28rem; font-weight: 700; margin: 2px 0 4px; }}

    /* Clean Modal Dialog */
    dialog#help-dialog {{
      border: none;
      border-radius: 14px;
      padding: 0;
      width: min(94vw, 720px);
      max-height: 86vh;
      background: transparent;
      box-shadow: 0 24px 48px rgba(15, 23, 42, 0.2);
    }}
    dialog#help-dialog::backdrop {{
      background: rgba(15, 23, 42, 0.45);
      backdrop-filter: blur(2px);
    }}
    .modal-box {{
      background: var(--surface);
      color: var(--ink);
      border-radius: 14px;
      overflow-y: auto;
      max-height: 86vh;
      display: flex;
      flex-direction: column;
    }}
    .modal-head {{
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      background: var(--surface);
      z-index: 2;
    }}
    .modal-head h2 {{ margin: 0; font-size: 1rem; }}
    .modal-close {{
      background: var(--subtle);
      color: var(--ink);
      border: none;
      border-radius: 6px;
      padding: 5px 10px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }}
    .modal-close:hover {{ background: #e2e8f0; }}
    .tab-bar {{
      display: flex;
      gap: 4px;
      padding: 0 20px;
      border-bottom: 1px solid var(--border);
      background: #f8fafc;
    }}
    .tab-btn {{
      background: transparent;
      border: none;
      border-bottom: 2px solid transparent;
      padding: 10px 12px;
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--muted);
      cursor: pointer;
    }}
    .tab-btn.active {{ color: var(--accent); border-bottom-color: var(--accent); }}
    .modal-body {{ padding: 18px 20px 22px; font-size: 0.86rem; line-height: 1.5; color: #334155; }}
    .tab-panel[hidden] {{ display: none; }}
    .formula-box {{
      background: #f8fafc;
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      border-radius: 8px;
      padding: 11px 13px;
      font-size: 0.83rem;
      margin: 12px 0;
      line-height: 1.55;
      color: var(--ink);
    }}
    .guide-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
      margin-top: 10px;
    }}
    .guide-item {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 0.82rem;
      line-height: 1.45;
    }}
    .guide-item strong {{ display: block; color: var(--ink); margin-bottom: 3px; }}
    .guide-item code {{ background: var(--subtle); padding: 1px 4px; border-radius: 4px; font-size: 0.84em; }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.78rem; padding: 10px 0 0; }}
    footer a {{ color: var(--muted); }}

    @media (max-width: 1080px) {{
      .kpi-strip {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
      .exec-grid, .charts-grid, .sim-layout {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 680px) {{
      body {{ padding: 14px; }}
      .kpi-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .sim-inputs-grid, .sim-stress-grid, .guide-grid {{ grid-template-columns: 1fr; }}
      .workspace-nav {{ width: 100%; justify-content: space-between; }}
      .nav-tab {{ flex: 1; justify-content: center; padding: 7px 8px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header class="topbar">
      <div class="brand">
        <h1>Monitor Macro Uruguay / LatAm</h1>
        <span class="date-pill">Cierre {html.escape(last_date_str)}</span>
      </div>
      <div class="top-actions">
        <button type="button" class="btn-ghost" id="open-guide-btn">Guía de cálculos</button>
        <button type="button" class="btn-dark" id="download-csv-btn">Exportar CSV</button>
      </div>
    </header>

    {html_kpi_strip}

    <nav class="workspace-nav" role="tablist" aria-label="Vistas del tablero">
      <button type="button" class="nav-tab active" role="tab" id="nav-overview" aria-selected="true" data-view="overview">Resumen</button>
      <button type="button" class="nav-tab" role="tab" id="nav-charts" aria-selected="false" data-view="charts">Gráficos <span class="nav-count">4</span></button>
      <button type="button" class="nav-tab" role="tab" id="nav-simulator" aria-selected="false" data-view="simulator">Simulador</button>
    </nav>

    <div id="view-overview" class="view-panel">
      {html_brief_alerts}
      <section class="card">
        <div class="card-head">
          <h2>Mercado hoy</h2>
          <button type="button" class="link-btn" id="open-metrics-help-btn">Fórmulas e indicadores</button>
        </div>
        {html_table}
      </section>
    </div>

    <div id="view-charts" class="view-panel" hidden>
      <section class="charts-grid">
        <div class="card chart-card">
          <div class="chart-head"><h3>Presión cambiaria y UI BCU</h3><span class="chart-sub">% acum. 1A</span></div>
          {div_fx}
        </div>
        <div class="card chart-card">
          <div class="chart-head"><h3>Commodities y tasa US 10Y</h3><span class="chart-sub">% acum. / % anual</span></div>
          {div_drv}
        </div>
        <div class="card chart-card">
          <div class="chart-head"><h3>Ranking por horizonte</h3><span class="chart-sub">{html.escape(rate_note)}</span></div>
          {div_bar}
        </div>
        <div class="card chart-card">
          <div class="chart-head"><h3>Correlación diaria</h3><span class="chart-sub">60 días hábiles · sin UI</span></div>
          {div_corr}
        </div>
      </section>
    </div>

    <div id="view-simulator" class="view-panel" hidden>
      <section class="card">
        <div class="card-head">
          <h2>Simulador de márgenes, caja y escenarios</h2>
          <button type="button" class="link-btn" id="open-sim-help-btn">¿Cómo calcula?</button>
        </div>
        <div class="sim-controls-bar">
          <div class="seg-group">
            <span class="seg-lbl">Perfil</span>
            <div class="seg">
              <button type="button" class="sim-btn active" data-preset="importadora">Importadora</button>
              <button type="button" class="sim-btn" data-preset="exportadora">Exportadora</button>
              <button type="button" class="sim-btn" data-preset="brasil">Brasil</button>
            </div>
          </div>
          <div class="seg-group">
            <span class="seg-lbl">Horizonte</span>
            <div class="seg">
              <button type="button" class="horizon-btn" data-horizon="5d">5D</button>
              <button type="button" class="horizon-btn active" data-horizon="ytd">YTD</button>
              <button type="button" class="horizon-btn" data-horizon="1y">1A</button>
              <button type="button" class="horizon-btn" data-horizon="custom">Escenario futuro</button>
            </div>
          </div>
        </div>

        <div class="sim-stress" id="sim-stress-box" hidden>
          <div class="sim-stress-head">
            <span>Proyección de escenario (vs. cierre de hoy)</span>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button type="button" class="stress-chip" data-stress="base">Hoy (0%)</button>
              <button type="button" class="stress-chip" data-stress="mild">Dólar +5% / UI +3%</button>
              <button type="button" class="stress-chip" data-stress="shock">Shock +10% USD</button>
            </div>
          </div>
          <div class="sim-stress-grid">
            <div class="stress-field">
              <div class="stress-top"><label for="f-usd">USD/UYU ($)</label><input id="f-usd" type="number" step="0.25" min="1" value="40" /></div>
              <div class="sim-note" id="f-usd-delta">--</div>
            </div>
            <div class="stress-field">
              <div class="stress-top"><label for="f-brl">BRL/UYU ($)</label><input id="f-brl" type="number" step="0.10" min="0.5" value="7.5" /></div>
              <div class="sim-note" id="f-brl-delta">--</div>
            </div>
            <div class="stress-field">
              <div class="stress-top"><label for="f-ui">UI proyectada (%)</label><input id="f-ui" type="number" step="0.5" min="-20" max="100" value="3.0" /></div>
              <div class="sim-note">Inflación local en el período</div>
            </div>
          </div>
        </div>

        <div class="sim-layout">
          <div class="sim-left">
            <div class="sim-inputs-grid">
              <div class="sim-group">
                <h3>Costos (% del total)</h3>
                <div class="sim-row"><label for="c-usd">En USD</label><input id="c-usd" type="number" min="0" max="100" value="75" /></div>
                <div class="sim-row"><label for="c-brl">En BRL</label><input id="c-brl" type="number" min="0" max="100" value="0" /></div>
                <div class="sim-row"><label for="c-ui">Locales (UYU / UI)</label><input id="c-ui" type="number" min="0" max="100" value="25" /></div>
                <div class="sim-note" id="c-sum-note">Suma: 100%</div>
              </div>
              <div class="sim-group">
                <h3>Ingresos (% del total)</h3>
                <div class="sim-row"><label for="r-usd">En USD</label><input id="r-usd" type="number" min="0" max="100" value="0" /></div>
                <div class="sim-row"><label for="r-brl">En BRL</label><input id="r-brl" type="number" min="0" max="100" value="0" /></div>
                <div class="sim-row"><label for="r-uyu">En UYU fijos</label><input id="r-uyu" type="number" min="0" max="100" value="100" /></div>
                <div class="sim-note" id="r-sum-note">Suma: 100%</div>
              </div>
            </div>
            <div class="sim-cash-box">
              <span class="seg-lbl">Caja mensual</span>
              <label for="s-sales">Facturación (UYU) <input id="s-sales" type="number" min="0" step="50000" value="1000000" /></label>
              <label for="s-margin">Margen (%) <input id="s-margin" type="number" min="1" max="95" step="1" value="20" style="width:66px;" /></label>
            </div>
          </div>

          <div class="result-panel">
            <div class="res-pair">
              <div>
                <div class="res-lbl">Costos en UYU</div>
                <div class="res-subval" id="kpi-cost">--</div>
              </div>
              <div>
                <div class="res-lbl">Ingresos en UYU</div>
                <div class="res-subval" id="kpi-rev">--</div>
              </div>
            </div>
            <div>
              <div class="res-lbl">Efecto neto sobre margen</div>
              <div class="res-hero-val" id="kpi-margin">--</div>
              <div class="res-msg" id="kpi-msg"></div>
            </div>
            <div class="res-cash">
              <div class="res-lbl">Impacto estimado en caja</div>
              <div class="res-cash-val" id="kpi-cash">--</div>
              <div class="res-msg" id="kpi-breakeven"></div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <dialog id="help-dialog" aria-labelledby="help-dialog-title">
      <div class="modal-box">
        <div class="modal-head">
          <h2 id="help-dialog-title">Guía de cálculos y simulador</h2>
          <button type="button" class="modal-close" id="close-help-btn" aria-label="Cerrar">Cerrar</button>
        </div>
        <div class="tab-bar" role="tablist">
          <button type="button" class="tab-btn active" role="tab" id="tab-sim-btn" aria-selected="true" data-tab="sim">Simulador</button>
          <button type="button" class="tab-btn" role="tab" id="tab-metrics-btn" aria-selected="false" data-tab="metrics">Indicadores</button>
        </div>
        <div class="modal-body">
          <div id="panel-sim" class="tab-panel">
            <p style="margin-top:0;">
              El simulador estima cómo la variación del dólar (<code>USD/UYU</code>), el real (<code>BRL/UYU</code>) y la <code>UI (BCU)</code> afectan el margen y la caja mensual si los precios en pesos permanecen fijos.
            </p>
            <div class="formula-box" id="sim-live-breakdown">
              <strong>Cálculo actual (<span id="live-h-label">Año corrido (YTD)</span>):</strong><br />
              Costos: <span id="live-cost-formula">--</span><br />
              Ingresos: <span id="live-rev-formula">--</span><br />
              Margen neto: <span id="live-margin-formula">--</span>
            </div>
            <div class="guide-grid">
              <div class="guide-item">
                <strong>Ponderación de costos e ingresos</strong>
                Los pesos se normalizan al 100% y se multiplican por la variación del horizonte elegido (5D, YTD, 1A o escenario futuro). Los ingresos en <code>UYU fijos</code> varían <code>0%</code>.
              </div>
              <div class="guide-item">
                <strong>Efecto neto sobre margen</strong>
                Usa cociente <code>((1 + ΔIngresos) ÷ (1 + ΔCostos) − 1) × 100</code> para medir con exactitud la pérdida o ganancia relativa frente al nuevo costo.
              </div>
              <div class="guide-item">
                <strong>Impacto mensual en caja</strong>
                <code>Facturación × [ΔIngresos − (1 − Margen) × ΔCostos]</code>. Traduce los puntos porcentuales a pesos mensuales estimados.
              </div>
              <div class="guide-item">
                <strong>Remarcación de equilibrio</strong>
                Calcula <code>(ΔCostos − ΔIngresos) ÷ peso ingresos UYU fijos</code>: cuánto ajustar la lista en pesos para sostener el margen porcentual.
              </div>
            </div>
          </div>
          <div id="panel-metrics" class="tab-panel" hidden>
            <p style="margin-top:0;">
              Combina cierres diarios de <em>Yahoo Finance</em> con datos oficiales del <strong>BCU</strong> vía <em>datosUruguay.com</em>.
            </p>
            <div class="guide-grid">
              <div class="guide-item">
                <strong>Var 1D, 5D, YTD y 1A</strong>
                Variación porcentual frente a 1 rueda, 5 ruedas, último cierre del año previo (YTD) y 1 año. Para <code>US 10Y Yield</code> se muestra en puntos básicos (<code>100 bps = 1,00%</code>).
              </div>
              <div class="guide-item">
                <strong>Vol 20D</strong>
                Desvío estándar de los últimos 20 días hábiles anualizado en <code>%</code> (<code>× √252</code>), o diario en <code>bps/d</code> para tasa US 10Y.
              </div>
              <div class="guide-item">
                <strong>Z-Score 1D</strong>
                <code>(Hoy − media 20D previa) ÷ desvío 20D</code>. Valores <code>|Z| ≥ 2.0σ</code> se destacan en ámbar como movimientos atípicos. Excluido en <code>UI (BCU)</code>.
              </div>
              <div class="guide-item">
                <strong>Rango 52S</strong>
                Mínimo y máximo del último año. La barra ubica el cierre actual entre <code>0%</code> (piso anual) y <code>100%</code> (techo anual).
              </div>
              <div class="guide-item">
                <strong>TCR Real (USD ÷ UI BCU)</strong>
                Serie activable en la leyenda del primer gráfico: sobre <code>0%</code> el dólar sube por encima de la UI; debajo indica atraso cambiario real.
              </div>
              <div class="guide-item">
                <strong>Correlación (60 ruedas)</strong>
                Correlación de Pearson sobre cambios diarios observados en los últimos 60 días hábiles, sin rellenar feriados y excluyendo <code>UI (BCU)</code>.
              </div>
            </div>
          </div>
        </div>
      </div>
    </dialog>

    <footer>
      {html.escape(source_summary)} · Datos BCU vía <a href="https://datosuruguay.com" target="_blank" rel="noopener">datosUruguay.com</a> (CC-BY-4.0)
    </footer>
  </main>

  <script>
    const SIM_DATA = {sim_payload_json};
    const CSV_TEXT = {csv_payload_json};
    const PRESETS = {{
      importadora: {{ cUsd: 75, cBrl: 0, cUi: 25, rUsd: 0, rBrl: 0, rUyu: 100 }},
      exportadora: {{ cUsd: 35, cBrl: 0, cUi: 65, rUsd: 90, rBrl: 0, rUyu: 10 }},
      brasil:      {{ cUsd: 20, cBrl: 45, cUi: 35, rUsd: 0, rBrl: 0, rUyu: 100 }},
    }};
    const HORIZON_LABELS = {{
      "5d": "Últimos 5 días hábiles",
      "ytd": "Año corrido (YTD)",
      "1y": "Último año (1A)",
      "custom": "Escenario futuro",
    }};
    const SPOT_USD = (SIM_DATA.usd_uyu && SIM_DATA.usd_uyu.spot > 0) ? SIM_DATA.usd_uyu.spot : 40.0;
    const SPOT_BRL = (SIM_DATA.brl_uyu && SIM_DATA.brl_uyu.spot > 0) ? SIM_DATA.brl_uyu.spot : 7.5;
    let currentHorizon = "ytd";

    function val(id) {{ return Math.max(0, Number(document.getElementById(id).value) || 0); }}
    function fmtPct(n, dec) {{ return (n >= 0 ? "+" : "") + n.toFixed(dec) + "%"; }}

    function switchMainView(viewName) {{
      ["overview", "charts", "simulator"].forEach((name) => {{
        const active = name === viewName;
        document.getElementById("view-" + name).hidden = !active;
        const tab = document.getElementById("nav-" + name);
        tab.classList.toggle("active", active);
        tab.setAttribute("aria-selected", String(active));
      }});
      if (viewName === "charts") {{
        requestAnimationFrame(() => {{
          document.querySelectorAll("#view-charts .js-plotly-plot").forEach((el) => {{
            if (window.Plotly && window.Plotly.Plots) window.Plotly.Plots.resize(el);
          }});
        }});
      }}
    }}

    document.querySelectorAll(".nav-tab").forEach((tab) => {{
      tab.addEventListener("click", () => switchMainView(tab.dataset.view));
    }});

    const jumpAlertsBtn = document.getElementById("jump-alerts-btn");
    if (jumpAlertsBtn) {{
      jumpAlertsBtn.addEventListener("click", () => {{
        switchMainView("overview");
        const target = document.getElementById("alerts-card");
        if (target) target.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
      }});
    }}

    function applyStressPreset(kind) {{
      if (kind === "mild") {{
        document.getElementById("f-usd").value = (SPOT_USD * 1.05).toFixed(2);
        document.getElementById("f-brl").value = SPOT_BRL.toFixed(2);
        document.getElementById("f-ui").value = "3.0";
      }} else if (kind === "shock") {{
        document.getElementById("f-usd").value = (SPOT_USD * 1.10).toFixed(2);
        document.getElementById("f-brl").value = (SPOT_BRL * 0.95).toFixed(2);
        document.getElementById("f-ui").value = "3.5";
      }} else {{
        document.getElementById("f-usd").value = SPOT_USD.toFixed(2);
        document.getElementById("f-brl").value = SPOT_BRL.toFixed(2);
        document.getElementById("f-ui").value = "0.0";
      }}
    }}

    function setHorizon(h) {{
      currentHorizon = h;
      document.querySelectorAll(".horizon-btn").forEach((btn) => {{
        btn.classList.toggle("active", btn.dataset.horizon === h);
      }});
      recalcSim();
    }}

    function recalcSim() {{
      const h = currentHorizon;
      const isCustom = h === "custom";
      document.getElementById("sim-stress-box").hidden = !isCustom;

      const cUsd = val("c-usd"), cBrl = val("c-brl"), cUi = val("c-ui");
      const rUsd = val("r-usd"), rBrl = val("r-brl"), rUyu = val("r-uyu");
      const cSum = cUsd + cBrl + cUi || 1;
      const rSum = rUsd + rBrl + rUyu || 1;

      document.getElementById("c-sum-note").textContent = "Suma: " + (cUsd + cBrl + cUi).toFixed(0) + "% (normalizado al 100%)";
      document.getElementById("r-sum-note").textContent = "Suma: " + (rUsd + rBrl + rUyu).toFixed(0) + "% (normalizado al 100%)";

      let dUsd = 0, dBrl = 0, dUi = 0;
      if (isCustom) {{
        const targetUsd = val("f-usd");
        const targetBrl = val("f-brl");
        const targetUi = Number(document.getElementById("f-ui").value) || 0;
        dUsd = SPOT_USD > 0 ? ((targetUsd / SPOT_USD) - 1) * 100 : 0;
        dBrl = SPOT_BRL > 0 ? ((targetBrl / SPOT_BRL) - 1) * 100 : 0;
        dUi = targetUi;
        document.getElementById("f-usd-delta").textContent = fmtPct(dUsd, 2) + " vs. hoy ($" + SPOT_USD.toFixed(2) + ")";
        document.getElementById("f-brl-delta").textContent = fmtPct(dBrl, 2) + " vs. hoy ($" + SPOT_BRL.toFixed(2) + ")";
      }} else {{
        dUsd = SIM_DATA.usd_uyu[h] || 0;
        dBrl = SIM_DATA.brl_uyu[h] || 0;
        dUi  = SIM_DATA.ui_bcu[h] || 0;
      }}

      const costPct = (cUsd / cSum) * dUsd + (cBrl / cSum) * dBrl + (cUi / cSum) * dUi;
      const revPct  = (rUsd / rSum) * dUsd + (rBrl / rSum) * dBrl + (rUyu / rSum) * 0;
      const netEffect = (((1 + revPct / 100) / (1 + costPct / 100)) - 1) * 100;

      const kpiCost = document.getElementById("kpi-cost");
      const kpiRev = document.getElementById("kpi-rev");
      const kpiMargin = document.getElementById("kpi-margin");
      const kpiMsg = document.getElementById("kpi-msg");
      const kpiCash = document.getElementById("kpi-cash");
      const kpiBreakeven = document.getElementById("kpi-breakeven");

      kpiCost.textContent = fmtPct(costPct, 2);
      kpiCost.style.color = costPct > 0 ? "#be123c" : (costPct < 0 ? "#1d4ed8" : "#64748b");
      kpiRev.textContent = fmtPct(revPct, 2);
      kpiRev.style.color = revPct > 0 ? "#1d4ed8" : (revPct < 0 ? "#be123c" : "#64748b");
      kpiMargin.textContent = (netEffect >= 0 ? "+" : "") + netEffect.toFixed(2) + " p.p.";
      kpiMargin.style.color = netEffect >= 0 ? "#047857" : "#be123c";

      if (netEffect < -1.0) {{
        kpiMsg.textContent = "Compresión de margen: evaluar ajuste de precios o cobertura cambiaria.";
      }} else if (netEffect > 1.0) {{
        kpiMsg.textContent = "Mejora relativa de margen frente a la evolución de costos.";
      }} else {{
        kpiMsg.textContent = "Impacto acotado en el período seleccionado.";
      }}

      const salesUyu = val("s-sales");
      const baseMarginPct = Math.min(95, val("s-margin"));
      const baseCostRatio = 1 - baseMarginPct / 100;
      const cashDelta = salesUyu * ((revPct / 100) - baseCostRatio * (costPct / 100));
      if (salesUyu > 0) {{
        kpiCash.textContent =
          (cashDelta >= 0 ? "+$" : "-$") + Math.abs(Math.round(cashDelta)).toLocaleString("es-UY") + " UYU/mes";
        kpiCash.style.color = cashDelta >= 0 ? "#047857" : "#be123c";
      }} else {{
        kpiCash.textContent = "--";
        kpiCash.style.color = "#64748b";
      }}

      const wRUyuNum = rUyu / rSum;
      if (costPct <= revPct) {{
        kpiBreakeven.textContent = "Sin remarcación necesaria para sostener el margen.";
      }} else if (wRUyuNum <= 1e-6) {{
        kpiBreakeven.textContent = "Ingresos 100% en USD/BRL: ajuste automático por tipo de cambio.";
      }} else {{
        const reqHike = (costPct - revPct) / wRUyuNum;
        kpiBreakeven.textContent =
          "Remarcación en UYU para sostener margen (" + baseMarginPct.toFixed(0) + "%): +" + reqHike.toFixed(2) + "%";
      }}

      const wCUsd = ((cUsd / cSum) * 100).toFixed(0);
      const wCBrl = ((cBrl / cSum) * 100).toFixed(0);
      const wCUi  = ((cUi / cSum) * 100).toFixed(0);
      const wRUsd = ((rUsd / rSum) * 100).toFixed(0);
      const wRBrl = ((rBrl / rSum) * 100).toFixed(0);
      const wRUyu = ((rUyu / rSum) * 100).toFixed(0);

      document.getElementById("live-h-label").textContent = HORIZON_LABELS[h] || h;
      document.getElementById("live-cost-formula").textContent =
        wCUsd + "% × USD/UYU (" + fmtPct(dUsd, 2) + ") + " +
        wCBrl + "% × BRL/UYU (" + fmtPct(dBrl, 2) + ") + " +
        wCUi + "% × UI (" + fmtPct(dUi, 2) + ") = " + fmtPct(costPct, 2);
      document.getElementById("live-rev-formula").textContent =
        wRUsd + "% × USD/UYU (" + fmtPct(dUsd, 2) + ") + " +
        wRBrl + "% × BRL/UYU (" + fmtPct(dBrl, 2) + ") + " +
        wRUyu + "% × UYU fijo (0.00%) = " + fmtPct(revPct, 2);
      document.getElementById("live-margin-formula").textContent =
        "((1 + " + (revPct / 100).toFixed(4) + ") ÷ (1 + " + (costPct / 100).toFixed(4) + ") − 1) × 100 = " +
        (netEffect >= 0 ? "+" : "") + netEffect.toFixed(2) + " p.p.";
    }}

    const helpDialog = document.getElementById("help-dialog");
    function switchHelpTab(tabName) {{
      const isSim = tabName === "sim";
      document.getElementById("panel-sim").hidden = !isSim;
      document.getElementById("panel-metrics").hidden = isSim;
      const tabSim = document.getElementById("tab-sim-btn");
      const tabMet = document.getElementById("tab-metrics-btn");
      tabSim.classList.toggle("active", isSim);
      tabMet.classList.toggle("active", !isSim);
      tabSim.setAttribute("aria-selected", String(isSim));
      tabMet.setAttribute("aria-selected", String(!isSim));
    }}

    function openHelpModal(tabName) {{
      recalcSim();
      switchHelpTab(tabName);
      if (typeof helpDialog.showModal === "function") {{
        helpDialog.showModal();
      }} else {{
        helpDialog.setAttribute("open", "");
      }}
    }}

    document.getElementById("open-sim-help-btn").addEventListener("click", () => openHelpModal("sim"));
    document.getElementById("open-guide-btn").addEventListener("click", () => openHelpModal("metrics"));
    document.getElementById("open-metrics-help-btn").addEventListener("click", () => openHelpModal("metrics"));
    document.getElementById("close-help-btn").addEventListener("click", () => helpDialog.close());
    document.getElementById("tab-sim-btn").addEventListener("click", () => switchHelpTab("sim"));
    document.getElementById("tab-metrics-btn").addEventListener("click", () => switchHelpTab("metrics"));
    helpDialog.addEventListener("click", (ev) => {{
      if (ev.target === helpDialog) helpDialog.close();
    }});

    document.querySelectorAll(".horizon-btn").forEach((btn) => {{
      btn.addEventListener("click", () => setHorizon(btn.dataset.horizon));
    }});

    document.querySelectorAll("[data-stress]").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        applyStressPreset(btn.dataset.stress);
        setHorizon("custom");
      }});
    }});

    document.querySelectorAll(".sim-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".sim-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const p = PRESETS[btn.dataset.preset];
        document.getElementById("c-usd").value = p.cUsd;
        document.getElementById("c-brl").value = p.cBrl;
        document.getElementById("c-ui").value = p.cUi;
        document.getElementById("r-usd").value = p.rUsd;
        document.getElementById("r-brl").value = p.rBrl;
        document.getElementById("r-uyu").value = p.rUyu;
        recalcSim();
      }});
    }});

    ["c-usd", "c-brl", "c-ui", "r-usd", "r-brl", "r-uyu", "f-usd", "f-brl", "f-ui", "s-sales", "s-margin"].forEach((id) => {{
      document.getElementById(id).addEventListener("input", recalcSim);
      document.getElementById(id).addEventListener("change", recalcSim);
    }});

    document.getElementById("download-csv-btn").addEventListener("click", () => {{
      const blob = new Blob(["\\uFEFF" + CSV_TEXT], {{ type: "text/csv;charset=utf-8;" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "macro_history_{html.escape(last_date_str)}.csv";
      a.click();
      URL.revokeObjectURL(url);
    }});

    applyStressPreset("base");
    recalcSim();
  </script>
</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_doc)


def update_readme(
    summary_df: pd.DataFrame,
    alerts: list[dict[str, str]],
    brief: list[str],
    sources: dict[str, str],
    readme_path: str = README_PATH,
) -> None:
    """Write V2 executive README.md with Morning Brief, alerts, table, charts, and documentation."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    markdown_table = format_markdown_summary(summary_df).to_markdown(index=False)
    brief_md = "\n".join(f"- {b}" for b in brief)
    alerts_md = "\n".join(
        f"- **[{a['severity'].upper()}] {a['title']}:** {a['detail']} *({a['action']})*"
        for a in alerts[:5]
    )
    sources_md = " | ".join(f"**{k}**: {v}" for k, v in sources.items())

    content = f"""# 🌎 Monitor Macroeconómico & Riesgo Cambiario V2 (Uruguay / LatAm)

Pipeline automatizado en Python orientado a **decisión financiera y gestión de costos empresariales** en Uruguay y la región: combina mercado internacional (`yfinance`) con datos oficiales del **Banco Central del Uruguay (UI y BRL/UYU)**, detección estadística de anomalías (`Z-Score`), alertas accionables, histórico en CSV y un **simulador interactivo de impacto en márgenes**.

*Última actualización automática: **{timestamp}***

> **📊 Versión interactiva + Simulador de Márgenes:** abrí [`docs/index.html`](./docs/index.html) (o activá **GitHub Pages → `/docs`** en este repositorio).  
> **📁 Histórico para Excel / Power BI:** [`data/macro_history.csv`](./data/macro_history.csv)

---

## 📝 Morning Brief Ejecutivo
{brief_md}

## 🚨 Radar de Alertas del Día
{alerts_md}

---

## 📊 Resumen de Mercado
{markdown_table}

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
GitHub Actions (.github/workflows/update_macro.yml — workflow_dispatch puntual Lun–Vie ~18:30 UY vía Google Apps Script)
```

## 📐 Criterios Metodológicos
- **Tasas vs. Precios:** `US 10Y Yield` (`^TNX`) reporta variaciones en **puntos básicos (`bps`)**; monedas, índices y commodities reportan variaciones porcentuales (`%`).
- **Competitividad Bilateral & Costos Locales:** incorpora `BRL/UYU` (pesos uruguayos por 1 real) y la **Unidad Indexada (`UI BCU`)** para medir brecha real entre dólar e inflación local indexada.
- **Volatilidad y Anomalías (`Z-Score 1D`):** mide la desviación estándar anualizada de 20 días hábiles y marca movimientos diarios atípicos (`|Z| ≥ 2.0σ`) o rupturas de **Rango 52S**.
- **Correlaciones (60 días hábiles):** calculadas sobre cambios diarios observados de activos de mercado (`pct_change()` en precios, `diff()` en tasas), excluyendo `UI (BCU)` por ser una interpolación diaria de inflación pasada.
- **Fuentes y Atribución:** {sources_md}. Datos oficiales del BCU consumidos vía [datosUruguay.com](https://datosuruguay.com) bajo licencia CC-BY-4.0; `USD/ARS` (`ARS=X`) refleja tipo de cambio oficial mayorista.

## 🔔 Notificaciones Automáticas (Email, WhatsApp, Slack y Telegram)

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate | Linux/Mac: source .venv/bin/activate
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
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    data, raw_data, data_sources = fetch_macro_bundle(period="1y")
    save_history_snapshot(data, HISTORY_CSV)
    metrics = compute_summary_metrics(data)
    corr = compute_correlations(data, window=60, raw_df=raw_data)
    active_alerts = detect_alerts(metrics)
    morning_brief = generate_morning_brief(metrics, active_alerts)
    generate_chart(data, metrics, corr)
    generate_interactive_dashboard(data, metrics, corr, active_alerts, morning_brief, data_sources)
    update_readme(metrics, active_alerts, morning_brief, data_sources)
    send_optional_alerts(
        active_alerts,
        morning_brief,
        data.index.max().strftime("%Y-%m-%d"),
        summary_df=metrics,
        chart_path=OUTPUT_IMG,
    )
    print("Tablero macro V2 actualizado exitosamente (estático + interactivo + histórico).")