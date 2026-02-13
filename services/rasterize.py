import geopandas as gpd
import rasterio
from rasterio.features import rasterize
import numpy as np

def rasterize_geojson(geojson_data, out_shape=(512, 512)):
    
    gdf = gpd.GeoDataFrame.from_features(geojson_data["features"])

    transform = rasterio.transform.from_bounds(
        *gdf.total_bounds,
        out_shape[1],
        out_shape[0]
    )

    mask = rasterize(
        [(geom, 1) for geom in gdf.geometry],
        out_shape=out_shape,
        transform=transform,
        fill=0,
        dtype="uint8"
    )

    return mask, transform
