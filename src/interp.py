import numpy as np
import xarray as xr


# ERA5 pressure levels
ERA5_LEVELS = np.array([
  1, 2, 3, 5, 7, 10, 20, 30, 50, 70,
  100, 125, 150, 175, 200, 225, 250,
  300, 350, 400, 450, 500, 550, 600, 650, 700, 750,
  775, 800, 825, 850, 875, 900, 925, 950, 975, 1000
])


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def _pressure_to_hpa(p):
    """
    Return pressure DataArray in hPa.
    UM output is in Pa; if units are missing, decide by magnitude.
    """
    p_units = str(p.attrs.get("units", "")).strip()

    if p_units == "Pa" or (p_units == "" and float(p.max()) > 2000.0):
        p = p / 100.0
    elif p_units not in ("hPa", "mbar", "mb", ""):
        raise ValueError(f"Unexpected pressure units: '{p_units}'")

    p.attrs["units"] = "hPa"
    return p


def _interp_logp_column(p_in, x_in, p_out, output_dtype=np.float32):
    """
    Interpolate one vertical column in log-pressure space.

    p_in  : pressure on model levels (hPa)
    x_in  : variable on model levels
    p_out : target pressure levels (hPa)
    """
    p_in = np.asarray(p_in)
    x_in = np.asarray(x_in)
    p_out = np.asarray(p_out)

    valid = np.isfinite(p_in) & np.isfinite(x_in) & (p_in > 0)

    if valid.sum() < 2:
        return np.full(p_out.shape, np.nan, dtype=output_dtype)

    p_valid = p_in[valid]
    x_valid = x_in[valid]

    # np.interp requires increasing x values
    order = np.argsort(p_valid)
    p_valid = p_valid[order]
    x_valid = x_valid[order]

    # Levels outside the column (e.g. below ground) become NaN
    out = np.interp(
        np.log(p_out),
        np.log(p_valid),
        x_valid,
        left=np.nan,
        right=np.nan,
    )

    return out.astype(output_dtype)


def _interp_dataarray(da, p_model, level_da, model_level_name, level_name,
                      pressure_name, output_dtype):
    """
    Interpolate one DataArray from model levels to pressure levels.
    """
    da = da.chunk({model_level_name: -1})

    da_pl = xr.apply_ufunc(
        _interp_logp_column,
        p_model,
        da,
        level_da,
        input_core_dims=[
            [model_level_name],
            [model_level_name],
            [level_name],
        ],
        output_core_dims=[[level_name]],
        vectorize=True,
        dask="parallelized",
        output_dtypes=[output_dtype],
        kwargs={"output_dtype": output_dtype},
    )

    # Keep a conventional dimension order
    other_dims = [d for d in da_pl.dims if d != level_name]
    da_pl = da_pl.transpose(level_name, *other_dims)

    da_pl.name = da.name
    da_pl.attrs = da.attrs.copy()
    da_pl.attrs["vertical_interpolation"] = (
        "Interpolated from UM theta model levels to pressure levels "
        "using log-pressure interpolation"
    )
    da_pl.attrs["pressure_source"] = pressure_name

    return da_pl.assign_coords({level_name: level_da})


# ----------------------------------------------------------------------
# Main function
# ----------------------------------------------------------------------
def interp_theta_to_pl(
    ds_to_interp,
    ds_pressure,
    pressure_name="p",
    target_levels=ERA5_LEVELS,
    model_level_name="model_level_number",
    level_name="level",
    vars_to_interp=None,
    output_dtype=np.float32,
):
    """
    Interpolate UM fields on theta model levels to pressure levels.

    Parameters
    ----------
    ds_to_interp : xr.Dataset or xr.DataArray
        Field(s) on theta model levels.
    ds_pressure : xr.Dataset or xr.DataArray
        Pressure on theta model levels (Pa or hPa). If a Dataset,
        the variable `pressure_name` is used.
    pressure_name : str
        Name of the pressure variable in ds_pressure.
    target_levels : array-like
        Target pressure levels in hPa (default: ERA5 37 levels).
    model_level_name : str
        Name of the model-level dimension.
    level_name : str
        Name of the output pressure-level dimension.
    vars_to_interp : list of str, optional
        Variables to interpolate (Dataset input only). Default: all
        variables that have `model_level_name` as a dimension.
    output_dtype : numpy dtype
        dtype of the output fields.

    Returns
    -------
    xr.Dataset or xr.DataArray (same type as ds_to_interp)
    """
    # --- Pressure on model theta levels, in hPa -----------------------
    if isinstance(ds_pressure, xr.Dataset):
        p_model = ds_pressure[pressure_name]
    else:
        p_model = ds_pressure
        pressure_name = p_model.name or pressure_name

    p_model = _pressure_to_hpa(p_model)
    p_model = p_model.chunk({model_level_name: -1})
    p_model.name = "pressure_model"
    p_model.attrs["long_name"] = "pressure on theta model levels"

    # --- Target pressure levels ---------------------------------------
    target_levels = np.asarray(target_levels)
    level_da = xr.DataArray(
        target_levels,
        dims=level_name,
        coords={level_name: target_levels},
        attrs={
            "long_name": "pressure",
            "units": "hPa",
            "positive": "down",
        },
    )

    common = dict(
        p_model=p_model,
        level_da=level_da,
        model_level_name=model_level_name,
        level_name=level_name,
        pressure_name=pressure_name,
        output_dtype=output_dtype,
    )

    # --- DataArray input: interpolate and return ----------------------
    if isinstance(ds_to_interp, xr.DataArray):
        return _interp_dataarray(ds_to_interp, **common)

    # --- Dataset input: loop over selected variables ------------------
    if vars_to_interp is None:
        vars_to_interp = [
            v for v in ds_to_interp.data_vars
            if v != pressure_name
            and model_level_name in ds_to_interp[v].dims
        ]

    ds_pl = xr.Dataset()
    for v in vars_to_interp:
        ds_pl[v] = _interp_dataarray(ds_to_interp[v], **common)

    # Preserve non-model-level coordinates such as latitude, longitude,
    # time, forecast_period, forecast_reference_time
    for coord in ds_to_interp.coords:
        if coord in ds_pl.coords:
            continue
        if model_level_name not in ds_to_interp[coord].dims:
            ds_pl = ds_pl.assign_coords({coord: ds_to_interp[coord]})

    ds_pl.attrs = ds_to_interp.attrs.copy()
    ds_pl.attrs["vertical_coordinate"] = "pressure"
    ds_pl.attrs["interpolation"] = (
        "log-pressure interpolation from UM theta model levels using "
        "pressure on theta levels"
    )
    return ds_pl