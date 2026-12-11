import numpy as np

def haversine_distance(lon, lat, clon, clat):
    R = 6371.0  # Earth radius in km

    lon_rad  = np.deg2rad(lon)
    lat_rad  = np.deg2rad(lat)
    clon_rad = np.deg2rad(clon)
    clat_rad = np.deg2rad(clat)

    dlon = lon_rad - clon_rad
    dlat = lat_rad - clat_rad

    a = (
        np.sin(dlat / 2.0) ** 2
        + np.cos(clat_rad) * np.cos(lat_rad) * np.sin(dlon / 2.0) ** 2
    )

    return 2.0 * R * np.arcsin(np.sqrt(a))