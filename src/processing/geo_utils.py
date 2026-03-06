from pyproj import CRS, Transformer
from config.config import *

def pixels_to_latlon(df):
    x_m = -BBOX_LIMIT + (df['centroid_x'] * METERS_PER_PIXEL_X)
    y_m = BBOX_LIMIT - (df['centroid_y'] * METERS_PER_PIXEL_Y)

    transformer = Transformer.from_crs(
        CRS.from_epsg(PROJECTION_CODE),
        CRS.from_epsg(4326),
        always_xy=True
    )

    lon, lat = transformer.transform(x_m.values, y_m.values)
    return lon, lat
