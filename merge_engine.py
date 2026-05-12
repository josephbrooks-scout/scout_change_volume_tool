from __future__ import annotations

import os
import re
from typing import Any, Optional, List

import pandas as pd


PR_TOKEN_RE = re.compile(r"^[0-9A-Z]{3}$")


# ============================================================
# PR parsing
# ============================================================
def split_pr_groups(pr_raw: Any) -> list[list[str]]:
    """
    Preserve OR groups.

    Examples
    --------
    +K8G+QQ9+3LH+9VS      -> [["K8G"], ["QQ9"], ["3LH"], ["9VS"]]
    +3LF/3LH+K8G+QQ9+9VS -> [["3LF", "3LH"], ["K8G"], ["QQ9"], ["9VS"]]
    """
    if pr_raw is None:
        return []

    s = str(pr_raw).strip()
    if not s or s.lower() in {"nan", "none", "<null>"}:
        return []

    s = s.replace(" ", "")
    s = re.sub(r"\++", "+", s)
    s = re.sub(r"/{2,}", "/", s)
    s = s.lstrip("+")

    groups: list[list[str]] = []
    for group in s.split("+"):
        group = group.strip()
        if not group:
            continue

        options = [tok.strip().lstrip("+").upper() for tok in group.split("/") if tok.strip()]
        options = [tok for tok in options if PR_TOKEN_RE.match(tok)]
        if options:
            groups.append(options)

    return groups


def expand_pr_rows(df: pd.DataFrame, pr_col: str) -> pd.DataFrame:
    """
    Expand each PR expression into grouped feature rows.

    Output:
      PR_Group   = full original expression
      PR_Token   = grouped display token, e.g. "3LF/3LH"
      PR_Options = underlying tokens, e.g. ["3LF", "3LH"]
    """
    out = df.copy()
    out["PR_Group"] = out[pr_col].astype(str)
    out["PR_Groups"] = out[pr_col].apply(split_pr_groups)

    rows = []
    for _, row in out.iterrows():
        for options in row["PR_Groups"]:
            new_row = row.copy()
            new_row["PR_Token"] = "/".join(options)
            new_row["PR_Options"] = options
            rows.append(new_row)

    if not rows:
        return pd.DataFrame(columns=list(out.columns) + ["PR_Token", "PR_Options"])

    result = pd.DataFrame(rows).drop(columns=["PR_Groups"])
    result = result[
        result["PR_Token"].notna()
        & (result["PR_Token"].astype(str).str.strip() != "")
        & (result["PR_Token"].astype(str).str.lower() != "nan")
        & (result["PR_Token"].astype(str).str.lower() != "<null>")
    ].copy()
    return result


# ============================================================
# basic helpers
# ============================================================
def _as_rate(x: Any) -> Optional[float]:
    if x is None:
        return None
    if isinstance(x, float) and pd.isna(x):
        return None

    if isinstance(x, str):
        s = x.strip()
        if not s or s.lower() in {"nan", "none", "<null>", "-"}:
            return None

        m = re.search(r"(\d+(?:\.\d+)?)\s*%", s)
        if m:
            return float(m.group(1)) / 100.0

        try:
            v = float(s)
        except ValueError:
            return None
        return v / 100.0 if v > 1.0 else v

    try:
        v = float(x)
    except Exception:
        return None
    return v / 100.0 if v > 1.0 else v


def _normalize_cell(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, float) and pd.isna(x):
        return ""
    return str(x).strip()


def _read_excel_first_sheet(x: Any) -> pd.DataFrame:
    df = pd.read_excel(x, sheet_name=0)
    if isinstance(df, dict):
        df = next(iter(df.values()))
    return df


def _pick_col(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
    low_map = {str(c).strip().lower(): c for c in df.columns}
    for cand in candidates:
        key = cand.strip().lower()
        if key in low_map:
            return low_map[key]
    return None


# ============================================================
# TUL prep
# ============================================================
def _prepare_tul_parts(tul_df: pd.DataFrame) -> pd.DataFrame:
    tul_item = _pick_col(tul_df, ["item", "position", "pos", "itemno"])
    tul_pl = _pick_col(tul_df, ["pl", "i position", "i-position", "i"])
    tul_nfuai = _pick_col(tul_df, ["nfuai", "nfu", "m/u/f", "u/f"])
    tul_part = _pick_col(tul_df, ["part_no", "part number", "part_number", "material", "partno"])
    tul_pou = _pick_col(tul_df, ["point of use", "point_of_use", "pou"])
    tul_z = _pick_col(tul_df, ["z"])
    tul_desc = _pick_col(tul_df, ["designation", "part designation", "description", "descr", "bezeichnung", "text"])
    tul_pr = _pick_col(tul_df, ["part val.", "part val", "pr", "pr_code", "pr code"])
    tul_node = _pick_col(tul_df, ["node name", "node", "node_name"])
    tul_qty = _pick_col(tul_df, ["uoq", "quantity", "qty", "qty.", "menge"])

    if tul_item is None or tul_part is None or tul_pr is None:
        raise KeyError(
            "TUL missing required columns.\n"
            "Need ITEM + Part Number + PART VAL./PR.\n"
            f"Available columns: {tul_df.columns.tolist()}"
        )

    qty_series = (
        pd.to_numeric(tul_df[tul_qty], errors="coerce").fillna(1)
        if tul_qty is not None
        else pd.Series([1] * len(tul_df), index=tul_df.index, dtype="float64")
    )

    out = pd.DataFrame({
        "ITEM": tul_df[tul_item],
        "PL": tul_df[tul_pl] if tul_pl else None,
        "NFUAI": tul_df[tul_nfuai] if tul_nfuai else None,
        "Part_No": tul_df[tul_part].astype(str).str.strip(),
        "Point_of_Use": tul_df[tul_pou] if tul_pou else None,
        "Z_Flag": tul_df[tul_z] if tul_z else None,
        "Description": tul_df[tul_desc] if tul_desc else None,
        "PR_Source": tul_df[tul_pr],
        "Node_Name": tul_df[tul_node] if tul_node else None,
        "Quantity": qty_series,
    })

    if "PL" in out.columns and out["PL"].notna().any():
        out["PL"] = out["PL"].astype(str).str.strip().str.upper()
        # Filter out "L" (logistics) and "I" (special positions) per recipe step 3
        out = out[~out["PL"].isin(["L", "I"])].copy()

    out["NFUAI"] = out["NFUAI"].astype(str).str.strip().str.upper()
    out["Is_Z_Part"] = out["Z_Flag"].astype(str).str.strip().str.upper().eq("Z")
    return out


# ============================================================
# COPP parser
# ============================================================
def _open_copp_sheet(path_or_file: Any) -> pd.DataFrame:
    xl = pd.ExcelFile(path_or_file)

    preferred_names = [
        "COPP - Lifecycle Average",
        "COPP",
        "Lifecycle Average",
    ]

    for name in preferred_names:
        if name in xl.sheet_names:
            return xl.parse(name, header=None)

    for s in xl.sheet_names:
        if "copp" in s.lower() or "lifecycle" in s.lower():
            return xl.parse(s, header=None)

    return xl.parse(xl.sheet_names[0], header=None)


def _row_rates(row: pd.Series) -> list[float]:
    vals = []
    for v in row.tolist():
        rate = _as_rate(v)
        if rate is not None and 0 <= rate <= 1:
            vals.append(rate)
    return vals


def _dedupe_adjacent(vals: list[float], tol: float = 1e-9) -> list[float]:
    out = []
    for v in vals:
        if not out or abs(out[-1] - v) > tol:
            out.append(v)
    return out


def _find_trim_row(raw: pd.DataFrame) -> int:
    max_scan = min(len(raw), 120)
    candidates = []

    for i in range(max_scan):
        row = raw.iloc[i]
        vals = _dedupe_adjacent(_row_rates(row))
        row_text = " | ".join(_normalize_cell(v).lower() for v in row.tolist())

        unique_rounded = len(set(round(v, 6) for v in vals))
        score = 0

        if len(vals) >= 6:
            score += 10
        if unique_rounded >= 3:
            score += 10
        if any(tag in row_text for tag in ["traveler", "terra", "pickup", "base", "mid", "high", "a8b", "a8c", "a9q"]):
            score += 8
        if all(v == 1.0 for v in vals) and vals:
            score -= 20

        if score > 0:
            candidates.append((score, i, vals))

    if not candidates:
        raise ValueError("Could not locate trim mix row in COPP sheet.")

    candidates.sort(reverse=True, key=lambda x: x[0])

    for _, i, vals in candidates:
        unique_rounded = len(set(round(v, 6) for v in vals))
        if len(vals) >= 6 and unique_rounded >= 3:
            return i

    return candidates[0][1]


def _find_pr_table_start(raw: pd.DataFrame, trim_row_idx: int) -> int:
    for i in range(trim_row_idx + 1, len(raw)):
        row = raw.iloc[i]
        values = [_normalize_cell(v).upper().lstrip("+") for v in row.tolist()]
        if any(PR_TOKEN_RE.match(v) for v in values):
            return i
    raise ValueError("Could not locate PR table start in COPP sheet.")


def _find_pr_column(raw: pd.DataFrame, start_row: int) -> int:
    best_col = None
    best_hits = -1

    for col in range(raw.shape[1]):
        hits = 0
        for i in range(start_row, min(start_row + 100, len(raw))):
            v = _normalize_cell(raw.iat[i, col]).upper().lstrip("+")
            if PR_TOKEN_RE.match(v):
                hits += 1
        if hits > best_hits:
            best_hits = hits
            best_col = col

    if best_col is None or best_hits <= 0:
        raise ValueError("Could not identify PR code column in COPP sheet.")

    return best_col


def _extract_trim_values_near_row(raw: pd.DataFrame, trim_row_idx: int) -> dict:
    candidate_rows = list(range(max(0, trim_row_idx - 2), min(len(raw), trim_row_idx + 3)))

    best_vals = None
    best_score = -1

    for i in candidate_rows:
        vals = _dedupe_adjacent(_row_rates(raw.iloc[i]))
        unique_rounded = len(set(round(v, 6) for v in vals))

        score = 0
        if len(vals) >= 6:
            score += 10
        if unique_rounded >= 3:
            score += 10
        if all(v == 1.0 for v in vals) and vals:
            score -= 20

        if score > best_score:
            best_score = score
            best_vals = vals

    if not best_vals or len(best_vals) < 6:
        raise ValueError(
            f"Found trim row near index {trim_row_idx}, but could not extract 6 trim values. "
            f"Best values found: {best_vals}"
        )

    vals = best_vals[:6]

    return {
        "Trim_Mix_SM0_Base": vals[0],
        "Trim_Mix_SM0_Mid": vals[1],
        "Trim_Mix_SM0_High": vals[2],
        "Trim_Mix_SM1_Base": vals[3],
        "Trim_Mix_SM1_Mid": vals[4],
        "Trim_Mix_SM1_High": vals[5],
    }


def _cell_is_flag(x: Any) -> bool:
    s = _normalize_cell(x).upper()
    return s in {"S", "-"}


def _cell_is_pct(x: Any) -> bool:
    return _as_rate(x) is not None


def _find_block_starts_for_row(raw: pd.DataFrame, row_idx: int, pr_col: int) -> list[int]:
    starts = []
    max_col = raw.shape[1] - 8

    for c in range(pr_col + 1, max_col + 1):
        flags_ok = all(_cell_is_flag(raw.iat[row_idx, c + k]) for k in range(3))
        pct_ok = all(_cell_is_pct(raw.iat[row_idx, c + k]) for k in range(3, 8))
        if flags_ok and pct_ok:
            starts.append(c)

    return starts


def _parse_side_from_block(raw: pd.DataFrame, row_idx: int, start_col: int) -> dict[str, Optional[float]]:
    """
    Parse:
      [S/-][S/-][S/-][100/0][100/0][100/0][final][final]
    Use flags + final rate, ignore the 100/0 distribution columns.
    """
    flags = [_normalize_cell(raw.iat[row_idx, start_col + k]).upper() for k in range(3)]
    final_candidates = [
        _as_rate(raw.iat[row_idx, start_col + 6]),
        _as_rate(raw.iat[row_idx, start_col + 7]),
    ]
    final_rate = next((v for v in final_candidates if v is not None), None)

    out = {"Base": 0.0, "Mid": 0.0, "High": 0.0}
    if final_rate is None:
        return out

    if flags[0] == "S":
        out["Base"] = final_rate
    if flags[1] == "S":
        out["Mid"] = final_rate
    if flags[2] == "S":
        out["High"] = final_rate
    return out


def _build_copp_lookup(cop_input: Any) -> pd.DataFrame:
    raw = _open_copp_sheet(cop_input)

    trim_row_idx = _find_trim_row(raw)
    trim_vals = _extract_trim_values_near_row(raw, trim_row_idx)
    pr_start_row = _find_pr_table_start(raw, trim_row_idx)
    pr_col = _find_pr_column(raw, pr_start_row)

    records = []

    for i in range(pr_start_row, len(raw)):
        pr_token = _normalize_cell(raw.iat[i, pr_col]).upper().lstrip("+")
        if not PR_TOKEN_RE.match(pr_token):
            continue

        starts = _find_block_starts_for_row(raw, i, pr_col)
        if len(starts) < 2:
            continue

        sm0 = _parse_side_from_block(raw, i, starts[0])
        sm1 = _parse_side_from_block(raw, i, starts[1])

        records.append({
            "PR_Token": pr_token,
            "Take_Rate_PR_SM0_Base": sm0["Base"],
            "Take_Rate_PR_SM0_Mid": sm0["Mid"],
            "Take_Rate_PR_SM0_High": sm0["High"],
            "Take_Rate_PR_SM1_Base": sm1["Base"],
            "Take_Rate_PR_SM1_Mid": sm1["Mid"],
            "Take_Rate_PR_SM1_High": sm1["High"],
            "Trim_Mix_SM0_Base": trim_vals["Trim_Mix_SM0_Base"],
            "Trim_Mix_SM0_Mid": trim_vals["Trim_Mix_SM0_Mid"],
            "Trim_Mix_SM0_High": trim_vals["Trim_Mix_SM0_High"],
            "Trim_Mix_SM1_Base": trim_vals["Trim_Mix_SM1_Base"],
            "Trim_Mix_SM1_Mid": trim_vals["Trim_Mix_SM1_Mid"],
            "Trim_Mix_SM1_High": trim_vals["Trim_Mix_SM1_High"],
        })

    if not records:
        raise ValueError("No PR rows could be parsed from COPP.")

    return pd.DataFrame(records).drop_duplicates(subset=["PR_Token"], keep="first")


# ============================================================
# attach COPP rates to grouped PR rows
# ============================================================
def _attach_copp_rates_for_groups(parts: pd.DataFrame, copp_lookup: pd.DataFrame) -> pd.DataFrame:
    """
    For grouped rows like PR_Token = '3LF/3LH',
    combine underlying token rates with OR logic.
    """
    rate_cols = [
        "Take_Rate_PR_SM0_Base",
        "Take_Rate_PR_SM0_Mid",
        "Take_Rate_PR_SM0_High",
        "Take_Rate_PR_SM1_Base",
        "Take_Rate_PR_SM1_Mid",
        "Take_Rate_PR_SM1_High",
        "Trim_Mix_SM0_Base",
        "Trim_Mix_SM0_Mid",
        "Trim_Mix_SM0_High",
        "Trim_Mix_SM1_Base",
        "Trim_Mix_SM1_Mid",
        "Trim_Mix_SM1_High",
    ]

    lookup_by_token = copp_lookup.set_index("PR_Token").to_dict(orient="index")

    records = []
    for _, row in parts.iterrows():
        options = row.get("PR_Options", [])
        if not isinstance(options, list):
            options = []

        matched = [lookup_by_token[tok] for tok in options if tok in lookup_by_token]
        new_row = row.copy()

        if matched:
            for col in rate_cols:
                vals = [m.get(col) for m in matched]
                vals = [v for v in vals if pd.notna(v)]
                new_row[col] = max(vals) if vals else None
        else:
            for col in rate_cols:
                new_row[col] = None

        records.append(new_row)

    return pd.DataFrame(records)


# ============================================================
# trim validity / remaining business rule hook
# ============================================================
def _infer_valid_buckets(row: pd.Series) -> dict[str, bool]:
    """
    Best-effort rule layer from the examples you showed.

    What this definitely supports:
    - grouped OR PRs like 3LF/3LH
    - COPP-driven active trims
    - a conservative fallback for rows where official examples only keep Base

    You may need to refine this if the official calculator has
    extra rules for NFUAI, Z parts, shared parts, or node context.
    """
    bucket_active = {
        "Base": bool(pd.notna(row.get("Take_Rate_PR_SM0_Base")) and float(row.get("Take_Rate_PR_SM0_Base") or 0) > 0),
        "Mid": bool(pd.notna(row.get("Take_Rate_PR_SM0_Mid")) and float(row.get("Take_Rate_PR_SM0_Mid") or 0) > 0),
        "High": bool(pd.notna(row.get("Take_Rate_PR_SM0_High")) and float(row.get("Take_Rate_PR_SM0_High") or 0) > 0),
    }

    # Example-driven fallback:
    # In the N / 206867439 example, official sheet kept only Base even when COPP rows looked broader.
    # Treat NFUAI N with no explicit grouped-or trim pattern as Base-only fallback.
    nfuai = str(row.get("NFUAI", "")).strip().upper()
    pr_token = str(row.get("PR_Token", "")).strip().upper()

    if nfuai == "N" and "/" not in pr_token:
        if bucket_active["Base"]:
            return {"Base": True, "Mid": False, "High": False}

    return bucket_active


# ============================================================
# explode trim buckets
# ============================================================
def _explode_by_trim_bucket(df: pd.DataFrame) -> pd.DataFrame:
    records = []

    for _, row in df.iterrows():
        pr_sm0 = {
            "Base": row.get("Take_Rate_PR_SM0_Base"),
            "Mid": row.get("Take_Rate_PR_SM0_Mid"),
            "High": row.get("Take_Rate_PR_SM0_High"),
        }
        pr_sm1 = {
            "Base": row.get("Take_Rate_PR_SM1_Base"),
            "Mid": row.get("Take_Rate_PR_SM1_Mid"),
            "High": row.get("Take_Rate_PR_SM1_High"),
        }
        trim_sm0 = {
            "Base": row.get("Trim_Mix_SM0_Base"),
            "Mid": row.get("Trim_Mix_SM0_Mid"),
            "High": row.get("Trim_Mix_SM0_High"),
        }
        trim_sm1 = {
            "Base": row.get("Trim_Mix_SM1_Base"),
            "Mid": row.get("Trim_Mix_SM1_Mid"),
            "High": row.get("Trim_Mix_SM1_High"),
        }

        valid = _infer_valid_buckets(row)

        for bucket in ["Base", "Mid", "High"]:
            new_row = row.copy()
            new_row["Trim_Bucket"] = bucket
            new_row["Take_Rate_PR_SM0"] = pr_sm0[bucket] if valid.get(bucket, False) else 0.0
            new_row["Take_Rate_PR_SM1"] = pr_sm1[bucket] if valid.get(bucket, False) else 0.0
            new_row["Trim_Mix_SM0"] = trim_sm0[bucket]
            new_row["Trim_Mix_SM1"] = trim_sm1[bucket]
            records.append(new_row)

    return pd.DataFrame(records)


# ============================================================
# official-style summary helper
# ============================================================
def build_official_style_summary(df: pd.DataFrame, side: str = "SM0") -> pd.DataFrame:
    take_col = "Final_TakeRate_SM0" if side.upper() == "SM0" else "Final_TakeRate_SM1"

    temp = df.copy()
    temp[take_col] = pd.to_numeric(temp[take_col], errors="coerce").fillna(0)

    pivot = (
        temp.pivot_table(
            index=["Part_No", "PR_Token"],
            columns="Trim_Bucket",
            values=take_col,
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
    )

    for c in ["Base", "Mid", "High"]:
        if c not in pivot.columns:
            pivot[c] = 0.0

    pivot = pivot.rename(columns={
        "Base": "RemBase",
        "Mid": "RemMid",
        "High": "RemHigh",
    })
    pivot["TotalRem"] = pivot["RemBase"] + pivot["RemMid"] + pivot["RemHigh"]
    return pivot


# ============================================================
# main
# ============================================================
def merge_data(tul_input: Any = None, cop_input: Any = None) -> pd.DataFrame:
    if tul_input is None or cop_input is None:
        base = os.path.dirname(os.path.abspath(__file__))
        tul_input = tul_input or os.path.join(base, "data", "TUL.xlsx")
        cop_input = cop_input or os.path.join(base, "data", "COP.xlsx")

    tul_df = _read_excel_first_sheet(tul_input)
    parts = _prepare_tul_parts(tul_df)
    parts = expand_pr_rows(parts, "PR_Source").drop(columns=["PR_Source"])

    copp_lookup = _build_copp_lookup(cop_input)
    merged = _attach_copp_rates_for_groups(parts, copp_lookup)
    merged = _explode_by_trim_bucket(merged)

    merged["Final_TakeRate_SM0"] = (
        pd.to_numeric(merged["Take_Rate_PR_SM0"], errors="coerce").fillna(0)
        * pd.to_numeric(merged["Trim_Mix_SM0"], errors="coerce").fillna(0)
    )

    merged["Final_TakeRate_SM1"] = (
        pd.to_numeric(merged["Take_Rate_PR_SM1"], errors="coerce").fillna(0)
        * pd.to_numeric(merged["Trim_Mix_SM1"], errors="coerce").fillna(0)
    )

    merged["Final_TakeRate"] = (
        merged["Final_TakeRate_SM0"].fillna(0) +
        merged["Final_TakeRate_SM1"].fillna(0)
    ) / 2.0

    return merged