from __future__ import annotations

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import requests
from pathlib import Path

app = FastAPI(title="Solar Tilt Optimizer (PVGIS proxy)")

PVGIS_BASE = "https://re.jrc.ec.europa.eu/api/v5_3"
STATIC_DIR = Path(__file__).parent / "static"

def pvgis_get(tool: str, params: dict) -> dict:
    url = f"{PVGIS_BASE}/{tool}"
    try:
        r = requests.get(url, params=params, timeout=30)
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail={"message": "PVGIS request failed", "error": str(e)})
    if r.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail={"message": "PVGIS error", "status": r.status_code, "text": r.text[:500]},
        )
    try:
        return r.json()
    except Exception:
        raise HTTPException(status_code=502, detail="PVGIS did not return JSON")

@app.get("/")
def root():
    index = STATIC_DIR / "index.html"
    return FileResponse(index)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/api/optimize")
def optimize(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    peakpower_kw: float = Query(1.0, gt=0),
    loss_pct: float = Query(14.0, ge=0, le=100),
    optimize_both: bool = Query(True),
):
    """
    Returns optimal tilt/azimuth using PVGIS PVcalc.
    PVGIS aspect convention: 0=south, 90=west, -90=east.
    """
    params = {
        "lat": lat,
        "lon": lon,
        "peakpower": peakpower_kw,
        "loss": loss_pct,
        "outputformat": "json",
    }
    if optimize_both:
        params["optimalangles"] = 1
    else:
        params["optimalinclination"] = 1

    data = pvgis_get("PVcalc", params)

    extracted = {
        "lat": lat,
        "lon": lon,
        "optimize_both": optimize_both,
        "aspect_convention": "PVGIS: 0=south, 90=west, -90=east",
    }

    inputs = data.get("inputs", {}) if isinstance(data, dict) else {}
    extracted["tilt_deg"] = inputs.get("angle")
    extracted["aspect_deg"] = inputs.get("aspect")

    totals = (data.get("outputs") or {}).get("totals") or {}
    fixed = totals.get("fixed") or {}
    extracted["E_y_kWh"] = fixed.get("E_y")
    extracted["H_hor_kWh_m2"] = fixed.get("H(h)") or fixed.get("H_hor")

    return {"extracted": extracted, "raw": data}

@app.get("/api/radiation_monthly")
def radiation_monthly(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    angle: float = Query(0.0, ge=0, le=90),
    aspect: float = Query(0.0, ge=-180, le=180),
):
    """
    Monthly irradiation (horizontal vs selected plane) using PVGIS MRcalc.
    """
    params = {
        "lat": lat,
        "lon": lon,
        "angle": angle,
        "aspect": aspect,
        "horirrad": 1,
        "optrad": 1,
        "selectrad": 1,
        "outputformat": "json",
    }
    return pvgis_get("MRcalc", params)
