import ee

ee.Initialize()

def analyze_polygon_with_gee(geojson_data):

    polygon = ee.Geometry.Polygon(
        geojson_data["features"][0]["geometry"]["coordinates"]
    )

    image = (
        ee.ImageCollection("COPERNICUS/S2_SR")
        .filterBounds(polygon)
        .filterDate("2023-01-01", "2023-12-31")
        .sort("CLOUDY_PIXEL_PERCENTAGE")
        .first()
    )

    ndbi = image.normalizedDifference(["B11", "B8"]).rename("NDBI")

    built_mask = ndbi.gt(0.1)
    legal_mask = ee.Image.constant(1).clip(polygon)

    encroachment = built_mask.updateMask(
        built_mask.And(legal_mask.Not())
    )

    vacancy = legal_mask.updateMask(
        legal_mask.And(built_mask.Not())
    )

    return {
        "encroachment": encroachment.getInfo(),
        "vacancy": vacancy.getInfo()
    }
