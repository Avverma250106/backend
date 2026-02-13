from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import json
import numpy as np
import tempfile
import shutil
import os

from services.alignment import align_geojson
from services.rasterize import rasterize_geojson
from services.satellite_mask import create_satellite_mask
from services.diffing import compute_diff

app = FastAPI(
    title="Industrial Land Violation Detection API",
    description="Detects encroachment and vacancy using GeoJSON + Satellite imagery",
    version="1.0"
)


@app.post("/analyze")
async def analyze_plot(
    geojson_file: UploadFile = File(...),
    satellite_image: UploadFile = File(...)
):
    try:
        # -----------------------------
        # 1. Load GeoJSON
        # -----------------------------
        geojson_bytes = await geojson_file.read()
        geojson_data = json.loads(geojson_bytes)

        # -----------------------------
        # 2. Align GeoJSON (Drift Fix)
        # -----------------------------
        aligned_geojson = align_geojson(
            geojson_data,
            x_offset=0,  # you can expose this as API param later
            y_offset=0
        )

        # -----------------------------
        # 3. Rasterize Legal Mask
        # -----------------------------
        legal_mask, transform = rasterize_geojson(
            aligned_geojson,
            out_shape=(512, 512)
        )

        # -----------------------------
        # 4. Read Satellite Image Properly
        # -----------------------------
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            shutil.copyfileobj(satellite_image.file, tmp)
            tmp_path = tmp.name

        satellite_mask = create_satellite_mask(tmp_path)

        os.remove(tmp_path)

        # -----------------------------
        # 5. Perform Diff Logic
        # -----------------------------
        encroachment, vacancy = compute_diff(
            legal_mask,
            satellite_mask
        )

        return JSONResponse({
            "encroachment_pixels": int(np.sum(encroachment)),
            "vacancy_pixels": int(np.sum(vacancy)),
            "encroachment_percentage": float(
                np.sum(encroachment) / np.sum(legal_mask) * 100
            ) if np.sum(legal_mask) > 0 else 0,
            "vacancy_percentage": float(
                np.sum(vacancy) / np.sum(legal_mask) * 100
            ) if np.sum(legal_mask) > 0 else 0,
            "status": "Analysis Complete"
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
