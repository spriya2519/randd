import io
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Inventory Analytics API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

ALIASES = {
    "code": ["code", "material code", "item code", "item"],
    "desc": ["description", "material description", "item description", "name"],
    "cat": ["category", "material group", "group", "type"],
    "oq": ["opening qty", "opening balance", "opening stock", "op qty"],
    "ov": ["opening value", "op value"],
    "rq": ["receipt qty", "incoming qty", "incoming", "received qty", "receipts"],
    "rv": ["receipt value", "incoming value", "received value"],
    "iq": ["issue qty", "issued qty", "issued", "issues", "consumption qty"],
    "iv": ["issue value", "issued value", "consumption value"],
    "cq": ["closing qty", "current balance", "current stock", "closing balance"],
    "cv": ["closing value", "current value", "current stock value"],
}


def norm(s):
    return "".join(c if c.isalnum() else " " for c in str(s).lower()).strip()


def map_columns(df):
    cols = {norm(c): c for c in df.columns}
    out = {}
    for field, names in ALIASES.items():
        hit = next((cols[n] for n in names if n in cols), None)
        if hit is None:
            hit = next((cols[k] for k in cols if any(n in k for n in names)), None)
        if hit is not None:
            out[field] = hit
    if "code" not in out and "desc" not in out:
        raise HTTPException(400, "Could not find a Code or Description column")
    d = pd.DataFrame(index=df.index)
    d["code"] = df[out.get("code", out.get("desc"))].astype(str)
    d["desc"] = df[out.get("desc", out.get("code"))].astype(str)
    d["cat"] = df[out["cat"]].astype(str) if "cat" in out else "Uncategorised"
    for f in ["oq", "ov", "rq", "rv", "iq", "iv"]:
        d[f] = pd.to_numeric(df[out[f]], errors="coerce").fillna(0) if f in out else 0.0
    d["cq"] = pd.to_numeric(df[out["cq"]], errors="coerce").fillna(0) if "cq" in out else d.oq + d.rq - d.iq
    d["cv"] = pd.to_numeric(df[out["cv"]], errors="coerce").fillna(0) if "cv" in out else d.ov + d.rv - d.iv
    return d


def analyze(d, days=365, thr=2.0, basis="iv", category="All"):
    categories = ["All"] + sorted(d.cat.unique().tolist())
    if category != "All":
        d = d[d.cat == category]
    d = d.copy()
    avg = (d.ov + d.cv) / 2
    d["turn"] = np.where(avg > 0, d.iv / avg.replace(0, np.nan), 0)
    daily = d.iq / days
    d["cover"] = np.where(daily > 0, d.cq / daily.replace(0, np.nan), np.inf)
    d["fsn"] = np.where(d.iq <= 0, "N", np.where(d.turn >= thr, "F", "S"))
    d = d.sort_values(basis, ascending=False)
    total = d[basis].sum() or 1
    before = d[basis].cumsum() - d[basis]
    d["abc"] = np.where(before / total < 0.7, "A", np.where(before / total < 0.9, "B", "C"))
    d["cum"] = d[basis].cumsum() / total * 100

    ov, rv, iv, cv = (d[c].sum() for c in ["ov", "rv", "iv", "cv"])
    turn = iv / ((ov + cv) / 2) if (ov + cv) else 0
    kpis = {
        "opening": ov, "receipts": rv, "issues": iv, "closing": cv, "items": len(d),
        "turnover": turn, "dio": days / turn if turn else 0,
        "stockouts": int(((d.cq <= 0) & (d.iq > 0)).sum()),
        "critical": int(((d.iq > 0) & (d.cq > 0) & (d.cover < 15)).sum()),
        "nonmoving_value": d.loc[d.fsn == "N", "cv"].sum(),
        "slow_value": d.loc[d.fsn == "S", "cv"].sum(),
        "a_share": d.loc[d.abc == "A", "cv"].sum() / cv * 100 if cv else 0,
    }
    matrix = [
        {"abc": a, "fsn": f, "count": int(((d.abc == a) & (d.fsn == f)).sum()),
         "value": d.loc[(d.abc == a) & (d.fsn == f), "cv"].sum()}
        for a in "ABC" for f in "FSN"
    ]
    by_cat = d.groupby("cat")[["rv", "iv", "cv"]].sum().reset_index().to_dict("records")
    d["cover"] = d["cover"].replace(np.inf, -1)  # -1 = no usage
    items = d.replace({np.nan: 0}).to_dict("records")
    return {"categories": categories, "kpis": kpis, "matrix": matrix, "by_category": by_cat, "items": items}


@app.post("/api/analyze")
async def analyze_file(
    file: UploadFile = File(...), days: int = Form(365), thr: float = Form(2.0),
    basis: str = Form("iv"), category: str = Form("All"),
):
    raw = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(raw)) if file.filename.lower().endswith(".csv") else pd.read_excel(io.BytesIO(raw))
    except Exception as e:
        raise HTTPException(400, f"Could not read file: {e}")
    return analyze(map_columns(df), days, thr, basis, category)


@app.get("/api/health")
def health():
    return {"ok": True}
