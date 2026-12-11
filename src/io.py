import sys
import warnings
import numpy as np
import xarray as xr
from pathlib import Path

import pandas as pd
import requests

warnings.filterwarnings(
    "ignore",
    message=r".*xarray will not decode the variable 'forecast_period'.*",
    category=FutureWarning,
)
warnings.filterwarnings(
    "ignore",
    message=r"The specified chunks separate the stored chunks.*",
    category=UserWarning,
)

# set the project root directory
# change cj0591 to your username on Gadi
PROJECT_ROOT = Path("/g/data/if69/cj0591/summer_project_explosive_cyclone")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def download_gridsat(datetimestr, output_dir, overwrite=False):
    """
    Download NOAA GridSat-B1 brightness temperature data.

    Parameters
    ----------
    datetimestr : str or datetime-like
        Requested UTC time, e.g. "2016-09-28 06:00:00".
    output_dir : str or Path
        Directory for downloaded NetCDF files.
    overwrite : bool, optional
        Whether to overwrite an existing file. Default is False.

    Returns
    -------
    pathlib.Path
        Path to the downloaded NetCDF file.
    """
    dt = pd.Timestamp(datetimestr)

    if dt.minute != 0 or dt.second != 0 or dt.hour % 3 != 0:
        raise ValueError("GridSat-B1 requires a 3-hourly UTC timestamp.")

    filename = f"GRIDSAT-B1.{dt:%Y.%m.%d.%H}.v02r01.nc"

    base_url = (
        "https://www.ncei.noaa.gov/data/"
        "geostationary-ir-channel-brightness-temperature-gridsat-b1/access"
    )
    url = f"{base_url}/{dt:%Y}/{filename}"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    filepath = output_dir / filename

    if filepath.exists() and not overwrite:
        return filepath

    temp_path = filepath.with_suffix(".nc.part")

    try:
        with requests.get(url, stream=True, timeout=120) as response:
            response.raise_for_status()

            with open(temp_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)

        temp_path.replace(filepath)

    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    return filepath

def read_ram3(exp_name, stream, var_inname, var_outname, config, chunks_opt, shift):
    """
    Function to read netcdf files of ACCESS-rAM3 and concatenate into one xarray dataset
    INPUT:
        exp_name : str
            Experiment name.
        stream : str
            Model output stream
        var_inname : str
            Variable name in the input files.
        var_outname : str
            Variable name in the returned dataset.
        config : str
            Configuration name
        chunks_opt : dict
            Chunk sizes passed to xarray when opening the files.
        shift : bool, optional
            Whether to apply the time shift implemented by this function.

    OUTPUT:
        xarray.Dataset
            Dataset containing the requested variable concatenated along time.
    """
    # open the single nc file
    def open_ram3_output(ncdir, variable, chunks_opt):
        paths = sorted(ncdir.glob(f"*{variable}-*.nc"))
        if not paths:
            raise FileNotFoundError(
                f"No file containing {variable!r} found in {ncdir}"
            )
        return xr.open_mfdataset(
            paths,
            combine="by_coords",
            chunks=chunks_opt,
            engine="netcdf4",
            parallel=False,
        )

    # all experiments stored in if69
    base_dir = PROJECT_ROOT / "data" / "raw" / f"{exp_name}"
    complete_set = []
    for date_dir in sorted(base_dir.glob("201609??T??00Z")):
        ncdir = date_dir / config / f"{stream}"
        if not ncdir.is_dir():
            continue
        source = open_ram3_output(ncdir, var_inname, chunks_opt)
        source = source.assign_coords(
            time=source.time + np.timedelta64(shift, "m")
        )
    
        complete_set.append(source)
    ds_full = (
        xr.concat(complete_set, dim="time", coords="minimal", compat="override")
        .sortby("time")
        .rename({var_inname: var_outname})
    )
    return ds_full

