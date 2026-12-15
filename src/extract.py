from datetime import datetime, timedelta, timezone
import time
import pandas as pd
import requests
import yfinance as yf

URUGUAY_TZ = timezone(timedelta(hours=-3))

TICKERS = {
    "USD/UYU": "UYU=X",
    "USD/BRL": "BRL=X",
    "USD/ARS": "ARS=X",
    "US 10Y Yield": "^TNX",
    "WTI Oil": "CL=F",
    "Gold": "GC=F",
    "Soja": "ZS=F",
    "DXY": "DX-Y.NYB",
}

# CBOT Soybeans (ZS=F) quotes in US cents per bushel: 1 metric ton = 36.7437 bushels -> USD/t = cents/bu * 0.367437
SOYBEAN_CENTS_BU_TO_USD_TON = 0.367437

ASSET_METADATA = {
    "USD/UYU": {"category": "fx", "unit": "UYU", "is_rate": False, "decimals": 2},
    "USD/BRL": {"category": "fx", "unit": "BRL", "is_rate": False, "decimals": 2},
    "BRL/UYU": {"category": "fx", "unit": "UYU/BRL", "is_rate": False, "decimals": 2},
    "USD/ARS": {"category": "fx", "unit": "ARS (Oficial)", "is_rate": False, "decimals": 2},
    "USD/ARS MEP": {"category": "fx", "unit": "ARS (MEP)", "is_rate": False, "decimals": 2},
    "USD/ARS Blue": {"category": "fx", "unit": "ARS (Blue)", "is_rate": False, "decimals": 2},
    "UI (BCU)": {"category": "index", "unit": "UYU/UI", "is_rate": False, "decimals": 4},
    "UR (BCU)": {"category": "index", "unit": "UYU/UR", "is_rate": False, "decimals": 2},
    "DXY": {"category": "fx", "unit": "Índice", "is_rate": False, "decimals": 2},
    "WTI Oil": {"category": "commodity", "unit": "USD/bbl", "is_rate": False, "decimals": 2},
    "Gold": {"category": "commodity", "unit": "USD/oz", "is_rate": False, "decimals": 2},
    "Soja": {"category": "commodity", "unit": "USD/t", "is_rate": False, "decimals": 2},
    "US 10Y Yield": {"category": "rate", "unit": "% anual", "is_rate": True, "decimals": 2},
}

RATE_ASSETS = {name for name, meta in ASSET_METADATA.items() if meta["is_rate"]}
NON_MARKET_CORR_ASSETS = {"UI (BCU)", "UR (BCU)"}
FX_ASSETS = ["USD/UYU", "USD/BRL", "BRL/UYU", "USD/ARS", "DXY"]
OPTIONAL_FX_ASSETS = ["USD/ARS MEP", "USD/ARS Blue", "UR (BCU)"]
COMMODITY_ASSETS = ["WTI Oil", "Gold", "Soja"]

DATOS_URUGUAY_ENDPOINTS = {
    "USD/UYU": ("https://datosuruguay.com/api/v1/exchange-rates/usd", 320),
    "UI (BCU)": ("https://datosuruguay.com/api/v1/indexed-units/ui", 450),
    "UR (BCU)": ("https://datosuruguay.com/api/v1/indexed-units/ur", 36),
    "BRL/UYU": ("https://datosuruguay.com/api/v1/exchange-rates/brl", 320),
}

ARGENTINA_DOLLAR_ENDPOINTS = {
    "USD/ARS MEP": "https://api.argentinadatos.com/v1/cotizaciones/dolares/bolsa",
    "USD/ARS Blue": "https://api.argentinadatos.com/v1/cotizaciones/dolares/blue",
}


def _extract_close_frame(raw_data: pd.DataFrame) -> pd.DataFrame:
    """Normalize yfinance output into a clean Close DataFrame with readable columns."""
    if raw_data is None or raw_data.empty:
        raise ValueError("yfinance devolvió un DataFrame vacío.")

    if isinstance(raw_data.columns, pd.MultiIndex):
        if "Close" not in raw_data.columns.get_level_values(0):
            raise ValueError("La respuesta de yfinance no contiene la columna 'Close'.")
        close_df = raw_data["Close"].copy()
    elif "Close" in raw_data.columns:
        close_df = raw_data[["Close"]].copy()
        if len(TICKERS) == 1:
            only_name = next(iter(TICKERS.keys()))
            close_df.columns = [only_name]
    else:
        close_df = raw_data.copy()

    inv_tickers = {v: k for k, v in TICKERS.items()}
    close_df = close_df.rename(columns=inv_tickers)
    ordered_cols = [name for name in TICKERS if name in close_df.columns]
    if not ordered_cols:
        raise ValueError("No se encontró ninguno de los tickers esperados en los datos descargados.")

    close_df = close_df[ordered_cols].sort_index()
    if "Soja" in close_df.columns:
        close_df["Soja"] = close_df["Soja"] * SOYBEAN_CENTS_BU_TO_USD_TON
    close_df.columns.name = None
    close_df.index.name = "Date"
    return close_df.dropna(how="all")


def filter_business_days(
    df: pd.DataFrame,
    as_of_uy: datetime | None = None,
    min_market_coverage: float = 0.5,
) -> pd.DataFrame:
    """Keep Mon–Fri dates up to Uruguay's local date and drop incomplete trailing sessions."""
    if df is None or df.empty:
        return df

    cleaned = df.copy()
    idx = pd.to_datetime(cleaned.index)
    if getattr(idx, "tz", None) is not None:
        idx = idx.tz_localize(None)
    cleaned.index = idx.normalize()
    cleaned.index.name = "Date"
    cleaned = cleaned.sort_index()
    cleaned = cleaned[~cleaned.index.duplicated(keep="last")]

    # Exclude Saturday (5) and Sunday (6) futures-open rows
    cleaned = cleaned[cleaned.index.day_of_week < 5]

    # Cut off dates beyond Uruguay's local calendar date (prevents next-UTC-day leak after 21:00 UY)
    now_uy = as_of_uy.astimezone(URUGUAY_TZ) if as_of_uy is not None else datetime.now(URUGUAY_TZ)
    max_uy_date = pd.Timestamp(now_uy.date())
    cleaned = cleaned[cleaned.index <= max_uy_date]

    # Drop incomplete trailing rows where most market tickers have not closed yet
    if len(cleaned.columns) > 0 and min_market_coverage > 0:
        min_valid = max(1, int(len(cleaned.columns) * min_market_coverage + 0.999999))
        while len(cleaned) > 2 and int(cleaned.iloc[-1].notna().sum()) < min_valid:
            cleaned = cleaned.iloc[:-1]

    return cleaned


def parse_datos_uruguay_series(payload: dict, name: str) -> pd.Series:
    """Parse datosUruguay REST JSON payload into a clean ascending Series."""
    records = payload.get("data", []) if isinstance(payload, dict) else []
    if not records:
        return pd.Series(dtype=float, name=name)

    df_tmp = pd.DataFrame(records)
    if "date" not in df_tmp.columns or "value" not in df_tmp.columns:
        return pd.Series(dtype=float, name=name)

    df_tmp["date"] = pd.to_datetime(df_tmp["date"], errors="coerce")
    df_tmp["value"] = pd.to_numeric(df_tmp["value"], errors="coerce")
    df_tmp = df_tmp.dropna(subset=["date", "value"]).sort_values("date")
    df_tmp = df_tmp.drop_duplicates(subset=["date"], keep="last")
    series = pd.Series(df_tmp["value"].to_numpy(dtype=float), index=df_tmp["date"], name=name)
    series.index.name = "Date"
    return series


def sanitize_isolated_spikes(series: pd.Series, pct_threshold: float = 0.10) -> pd.Series:
    """Remove non-positive values and isolated 1-day data-feed glitches that snap back immediately."""
    cleaned = series.where(series > 0).copy()
    valid = cleaned.dropna()
    if len(valid) < 3:
        return cleaned

    prev_vals = valid.shift(1)
    next_vals = valid.shift(-1)
    jump_in = (valid / prev_vals - 1.0).abs() > pct_threshold
    jump_out = (next_vals / valid - 1.0).abs() > pct_threshold
    reverts = ((valid - prev_vals) * (next_vals - valid)) < 0
    edge_drop = valid.isna()
    bad_idx = valid.index[jump_in & jump_out & reverts & (~edge_drop)]

    # Also catch an edge glitch on the very first point if it jumps >15% on day 2
    if len(valid) >= 2 and abs(valid.iloc[1] / valid.iloc[0] - 1.0) > 0.15:
        bad_idx = bad_idx.union(pd.Index([valid.index[0]]))

    if len(bad_idx) > 0:
        cleaned.loc[bad_idx] = pd.NA
    return cleaned


def fetch_bcu_series(url: str, name: str, limit: int = 350, timeout: int = 10) -> pd.Series:
    """Fetch an official BCU daily series via datosUruguay REST API (returns empty Series on failure)."""
    try:
        resp = requests.get(url, params={"limit": limit}, timeout=timeout)
        resp.raise_for_status()
        return parse_datos_uruguay_series(resp.json(), name=name)
    except Exception:
        return pd.Series(dtype=float, name=name)


def parse_argentina_dollar_series(records: list[dict] | object, name: str) -> pd.Series:
    """Parse ArgentinaDatos/DolarAPI historical JSON list into an ascending sell-rate Series."""
    if not isinstance(records, list) or not records:
        return pd.Series(dtype=float, name=name)

    df_tmp = pd.DataFrame(records)
    if "fecha" not in df_tmp.columns:
        return pd.Series(dtype=float, name=name)
    val_col = "venta" if "venta" in df_tmp.columns else ("compra" if "compra" in df_tmp.columns else None)
    if val_col is None:
        return pd.Series(dtype=float, name=name)

    df_tmp["date"] = pd.to_datetime(df_tmp["fecha"], errors="coerce")
    df_tmp["value"] = pd.to_numeric(df_tmp[val_col], errors="coerce")
    df_tmp = df_tmp.dropna(subset=["date", "value"]).sort_values("date")
    df_tmp = df_tmp.drop_duplicates(subset=["date"], keep="last")
    series = pd.Series(df_tmp["value"].to_numpy(dtype=float), index=df_tmp["date"], name=name)
    series.index.name = "Date"
    return series


def fetch_argentina_dollar_series(url: str, name: str, timeout: int = 12) -> pd.Series:
    """Fetch historical Argentina MEP/Blue daily series from ArgentinaDatos (empty Series on failure)."""
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return parse_argentina_dollar_series(resp.json(), name=name)
    except Exception:
        return pd.Series(dtype=float, name=name)


def enrich_with_local_macro(
    raw_close: pd.DataFrame,
    bcu_fetcher=fetch_bcu_series,
    ar_fetcher=None,
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Enrich Yahoo Finance close frame with official BCU (USD/UYU, BRL/UYU, UI, UR) and AR MEP/Blue."""
    enriched = raw_close.copy()
    sources: dict[str, str] = {"market": "Yahoo Finance (yfinance)"}
    target_idx = enriched.index
    max_date = target_idx.max()

    # 1) USD/UYU: prefer official BCU closing rate (more reliable than Yahoo UYU=X), fallback to Yahoo
    usd_url, usd_limit = DATOS_URUGUAY_ENDPOINTS["USD/UYU"]
    usd_bcu = bcu_fetcher(usd_url, "USD/UYU", limit=usd_limit)
    if not usd_bcu.empty:
        usd_bcu = sanitize_isolated_spikes(usd_bcu[usd_bcu.index <= max_date])
        usd_aligned = usd_bcu.reindex(target_idx)
        if usd_aligned.notna().sum() >= max(int(len(target_idx) * 0.6), 20):
            enriched["USD/UYU"] = usd_aligned
            sources["usd_uyu"] = "BCU oficial (vía datosUruguay.com)"

    # 2) BRL/UYU: prefer sanitized BCU rate, fallback to Yahoo cross (USD/UYU / USD/BRL)
    brl_url, brl_limit = DATOS_URUGUAY_ENDPOINTS["BRL/UYU"]
    brl_bcu = bcu_fetcher(brl_url, "BRL/UYU", limit=brl_limit)
    if not brl_bcu.empty:
        brl_bcu = sanitize_isolated_spikes(brl_bcu[brl_bcu.index <= max_date])
        brl_aligned = brl_bcu.reindex(target_idx)
    else:
        brl_aligned = pd.Series(dtype=float)

    if brl_aligned.notna().sum() >= max(int(len(target_idx) * 0.6), 20):
        enriched["BRL/UYU"] = brl_aligned
        sources["brl_uyu"] = "BCU oficial (vía datosUruguay.com)"
    elif "USD/UYU" in enriched.columns and "USD/BRL" in enriched.columns:
        enriched["BRL/UYU"] = enriched["USD/UYU"] / enriched["USD/BRL"]
        sources["brl_uyu"] = "Cruce derivado USD/UYU ÷ USD/BRL (Yahoo)"

    # 3) UI (BCU): align up to latest market date (UI is forward-published)
    ui_url, ui_limit = DATOS_URUGUAY_ENDPOINTS["UI (BCU)"]
    ui_bcu = bcu_fetcher(ui_url, "UI (BCU)", limit=ui_limit)
    if not ui_bcu.empty:
        ui_clipped = ui_bcu[ui_bcu.index <= max_date]
        ui_aligned = ui_clipped.reindex(target_idx.union(ui_clipped.index)).sort_index().ffill().reindex(target_idx)
        if ui_aligned.notna().sum() >= 20:
            enriched["UI (BCU)"] = ui_aligned
            sources["ui_bcu"] = "BCU oficial (vía datosUruguay.com)"

    # 4) UR (BCU): monthly unit published on the 1st of each month -> align via union index + ffill
    ur_url, ur_limit = DATOS_URUGUAY_ENDPOINTS["UR (BCU)"]
    ur_bcu = bcu_fetcher(ur_url, "UR (BCU)", limit=ur_limit)
    if not ur_bcu.empty:
        ur_clipped = ur_bcu[ur_bcu.index <= max_date]
        ur_aligned = ur_clipped.reindex(target_idx.union(ur_clipped.index)).sort_index().ffill().reindex(target_idx)
        if ur_aligned.notna().sum() >= 20:
            enriched["UR (BCU)"] = ur_aligned
            sources["ur_bcu"] = "BCU oficial (vía datosUruguay.com)"

    # 5) Argentina financial / border dollars (MEP & Blue) via ArgentinaDatos (graceful optional enrichment)
    effective_ar_fetcher = ar_fetcher
    if effective_ar_fetcher is None and bcu_fetcher is fetch_bcu_series:
        effective_ar_fetcher = fetch_argentina_dollar_series

    if effective_ar_fetcher is not None:
        loaded_ar: list[str] = []
        for col_name, ar_url in ARGENTINA_DOLLAR_ENDPOINTS.items():
            ar_series = effective_ar_fetcher(ar_url, col_name)
            if not ar_series.empty:
                ar_clipped = sanitize_isolated_spikes(ar_series[ar_series.index <= max_date])
                ar_aligned = (
                    ar_clipped.reindex(target_idx.union(ar_clipped.index))
                    .sort_index()
                    .ffill()
                    .reindex(target_idx)
                )
                if ar_aligned.notna().sum() >= max(int(len(target_idx) * 0.6), 20):
                    enriched[col_name] = ar_aligned
                    loaded_ar.append(col_name.replace("USD/ARS ", ""))
        if loaded_ar:
            sources["ar_fx"] = f"ArgentinaDatos / DolarAPI ({', '.join(loaded_ar)})"

    ordered = [col for col in ASSET_METADATA if col in enriched.columns]
    remaining = [col for col in enriched.columns if col not in ordered]
    enriched = enriched[ordered + remaining]
    enriched.columns.name = None
    return enriched, sources


def fetch_macro_bundle(period: str = "1y", retries: int = 2) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    """Download daily closes, enrich with Uruguay BCU data, and return (filled_df, raw_close_df, sources)."""
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            raw_download = yf.download(
                list(TICKERS.values()),
                period=period,
                interval="1d",
                progress=False,
                auto_adjust=False,
            )
            raw_close = filter_business_days(_extract_close_frame(raw_download))
            raw_enriched, sources = enrich_with_local_macro(raw_close)
            filled_df = raw_enriched.ffill().dropna()
            if len(filled_df) < 2:
                raise ValueError("Se necesitan al menos 2 días hábiles válidos para calcular variaciones.")
            return filled_df, raw_enriched, sources
        except Exception as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Error al descargar datos macroeconómicos: {last_error}") from last_error


def fetch_macro_data(period: str = "1y") -> pd.DataFrame:
    """Backward-compatible helper returning the aligned daily close DataFrame."""
    filled_df, _, _ = fetch_macro_bundle(period=period)
    return filled_df