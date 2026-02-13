from shapely.geometry import shape, mapping
from shapely.affinity import translate

def align_geojson(geojson_data, x_offset=0, y_offset=0):
    """
    Apply drift correction by shifting polygon
    """
    geom = shape(geojson_data["features"][0]["geometry"])
    
    corrected_geom = translate(geom, xoff=x_offset, yoff=y_offset)

    geojson_data["features"][0]["geometry"] = mapping(corrected_geom)
    return geojson_data
