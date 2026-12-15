import os
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

try:
    from extract import COMMODITY_ASSETS, FX_ASSETS
except ImportError:
    from src.extract import COMMODITY_ASSETS, FX_ASSETS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_IMG = os.path.join(BASE_DIR, "output", "macro_dashboard.png")

FX_STYLES = {
    "USD/UYU": {"color": "#1d4ed8", "ls": "-", "dash": "solid", "lw": 2.3, "label": "USD/UYU"},
    "USD/BRL": {"color": "#d97706", "ls": "-", "dash": "solid", "lw": 1.9, "label": "USD/BRL"},
    "BRL/UYU": {"color": "#0891b2", "ls": "-", "dash": "solid", "lw": 2.0, "label": "BRL/UYU"},
    "USD/ARS": {"color": "#4d7c0f", "ls": "-", "dash": "solid", "lw": 1.8, "label": "USD/ARS Of."},
    "USD/ARS MEP": {"color": "#0f766e", "ls": "--", "dash": "dash", "lw": 1.9, "label": "USD/ARS MEP"},
    "USD/ARS Blue": {"color": "#7c2d12", "ls": ":", "dash": "dot", "lw": 1.8, "label": "USD/ARS Blue"},
    "UI (BCU)": {"color": "#64748b", "ls": ":", "dash": "dot", "lw": 2.0, "label": "UI (BCU)"},
    "UR (BCU)": {"color": "#475569", "ls": "--", "dash": "dashdot", "lw": 1.8, "label": "UR (BCU)"},
    "DXY": {"color": "#db2777", "ls": "-", "dash": "solid", "lw": 2.5, "label": "DXY (Global)"},
}

DRIVER_STYLES = {
    "WTI Oil": {"color": "#dc2626", "ls": "-", "dash": "solid", "lw": 2.1, "label": "WTI Oil (% acum.)"},
    "Gold": {"color": "#ca8a04", "ls": "-", "dash": "solid", "lw": 2.1, "label": "Gold (% acum.)"},
    "Soja": {"color": "#16a34a", "ls": "-", "dash": "solid", "lw": 2.0, "label": "Soja USD/t (% acum.)"},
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
        "Monitor Macro & Riesgo Cambiario V3 — Uruguay / LatAm & Drivers Globales",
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
        "Fuentes: Yahoo Finance (Soja USD/t) • BCU vía datosUruguay.com (UI, UR, USD, BRL) • ArgentinaDatos (MEP/Blue) • UI/UR excluidas de correlaciones",
        ha="center",
        fontsize=8.3,
        color="#6b7280",
    )

    plt.savefig(output_path, dpi=250, bbox_inches="tight", facecolor="white")
    plt.close(fig)
