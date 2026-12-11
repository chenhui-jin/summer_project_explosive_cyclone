import os
import numpy as np
import xesmf as xe
import xarray as xr

def _target_grid(dres=0.25, lon0=90.0, lon1=175.0, lat0=-55.0, lat1=5.0):
    lat_c = np.arange(lat0, lat1 + dres / 2, dres)
    lon_c = np.arange(lon0, lon1 + dres / 2, dres)
    lat_b = np.append(lat_c - dres / 2, lat_c[-1] + dres / 2)
    lon_b = np.append(lon_c - dres / 2, lon_c[-1] + dres / 2)
    return xr.Dataset(coords={
        "lat":   (["lat"],   lat_c, {"units": "degrees_north"}),
        "lon":   (["lon"],   lon_c, {"units": "degrees_east"}),
        "lat_b": (["lat_b"], lat_b),
        "lon_b": (["lon_b"], lon_b),
    })

def _add_bounds_1d(ds):
    for c in ["lat", "lon"]:
        x = ds[c].values
        mid = 0.5 * (x[1:] + x[:-1])
        b = np.concatenate([[2 * x[0] - mid[0]], mid, [2 * x[-1] - mid[-1]]])
        if c == "lat":
            b = np.clip(b, -90.0, 90.0)
        ds = ds.assign_coords({f"{c}_b": (f"{c}_b", b)})
    return ds


def rg0p25(ds, weights="/g/data/if69/cj0591/summer_project_explosive_cyclone/data/derived/tracking/netcdf/weights.nc", margin=1.0):
    # --- standardise input ---
    ren = {k: v for k, v in {"latitude": "lat", "longitude": "lon"}.items() if k in ds.dims}
    ds = ds.rename(ren).sortby("lat")
    ds = ds.sel(lat=slice(-55 - margin, 5 + margin),
                lon=slice(90 - margin, 175 + margin))
    ds = _add_bounds_1d(ds)
    ds_out = _target_grid(dres=0.25, lon0=90.0, lon1=175.0, lat0=-55.0, lat1=5.0)

    # --- build or reuse weights ---
    reuse = weights is not None and os.path.exists(weights)
    regridder = xe.Regridder(
        ds, ds_out,
        method="conservative_normed",
        periodic=False,
        unmapped_to_nan=True,
        weights=weights if reuse else None,
    )
    if weights is not None and not reuse:
        regridder.to_netcdf(weights)

    ds_rg = regridder(ds, keep_attrs=True)
    return ds_rg.drop_vars(["lat_b", "lon_b"], errors="ignore")