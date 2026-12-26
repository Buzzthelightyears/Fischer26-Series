#!/usr/bin/env python3
"""
research/era5_wind_650hPa.py — replaces the PLACEHOLDER climatology in fischer26e_wind.py (R-WIND-2).

NOT part of the build: it needs the network, a Copernicus CDS account (~/.cdsapirc) and the
`cdsapi`, `xarray`/`netCDF4` and `numpy` packages. Run it once per theatre, paste the printed
tuple into `fischer26e_wind.CLIMATOLOGY_MEAN_MS` (and the 10 m figure into SURFACE_MEAN_MS),
change CLIMATOLOGY_BASIS to name the ERA5 request, and re-run the package.

What it does: pulls ERA5 monthly means of U and V at the pressure level nearest the station's
height and at 10 m for one grid point over 1991-2020, computes the monthly mean wind SPEED from
the hourly product (ERA5 'reanalysis-era5-pressure-levels', hourly, so that the mean of the
speed is taken, not the speed of the mean vector, which under-reads by the vector-averaging
loss), and prints the 12-month tuple in the module's format together with the fitted Weibull
shape per month (so WEIBULL_K can be replaced too).

    python3 era5_wind_650hPa.py --lat 48.0 --lon 37.0 --level 650 --name "Eastern Ukraine"
    python3 era5_wind_650hPa.py --lat 14.0 --lon 2.0  --level 650 --name "Central Sahel"

The station's pressure level: 3,200 m AGL over the design field (500 m) is about 3,700 m MSL,
ISA 647 hPa; the mountain corner (1,500 m field) is about 4,700 m MSL, 570 hPa: request 600 hPa
there. Hourly ERA5 for 30 years at one point is a few hundred MB per level; the script requests
one year at a time.
"""
import argparse
import math
import sys


def fit_weibull_k(speeds):
    """Maximum-likelihood Weibull shape by the standard fixed-point iteration."""
    x = [s for s in speeds if s > 0.0]
    k = 2.0
    for _ in range(100):
        lx = [math.log(v) for v in x]
        xk = [v ** k for v in x]
        s1 = sum(a * b for a, b in zip(xk, lx)) / sum(xk)
        k_new = 1.0 / (s1 - sum(lx) / len(lx))
        if abs(k_new - k) < 1e-6:
            break
        k = k_new
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--level", type=int, default=650, help="hPa")
    ap.add_argument("--years", default="1991-2020")
    ap.add_argument("--name", default="theatre")
    a = ap.parse_args()
    try:
        import cdsapi            # noqa: F401
        import xarray as xr      # noqa: F401
        import numpy as np       # noqa: F401
    except ImportError as e:
        sys.exit(f"needs cdsapi, xarray, numpy and a CDS account: {e}")
    import cdsapi
    import xarray as xr
    import numpy as np
    y0, y1 = (int(v) for v in a.years.split("-"))
    c = cdsapi.Client()
    monthly = {m: [] for m in range(1, 13)}
    monthly_10m = {m: [] for m in range(1, 13)}
    for year in range(y0, y1 + 1):
        fn = f"era5_{a.level}hPa_{year}_{a.lat}_{a.lon}.nc"
        c.retrieve("reanalysis-era5-pressure-levels", {
            "product_type": "reanalysis", "format": "netcdf",
            "variable": ["u_component_of_wind", "v_component_of_wind"],
            "pressure_level": str(a.level), "year": str(year),
            "month": [f"{m:02d}" for m in range(1, 13)], "day": [f"{d:02d}" for d in range(1, 32)],
            "time": [f"{h:02d}:00" for h in range(0, 24, 3)],
            "area": [a.lat + 0.125, a.lon - 0.125, a.lat - 0.125, a.lon + 0.125],
        }, fn)
        ds = xr.open_dataset(fn)
        spd = np.sqrt(ds["u"] ** 2 + ds["v"] ** 2).mean(dim=[d for d in ds["u"].dims if d not in ("time", "valid_time")])
        tdim = "valid_time" if "valid_time" in spd.dims else "time"
        for m in range(1, 13):
            monthly[m].extend(spd.sel({tdim: spd[tdim].dt.month == m}).values.ravel().tolist())
        fn10 = f"era5_10m_{year}_{a.lat}_{a.lon}.nc"
        c.retrieve("reanalysis-era5-single-levels", {
            "product_type": "reanalysis", "format": "netcdf",
            "variable": ["10m_u_component_of_wind", "10m_v_component_of_wind"], "year": str(year),
            "month": [f"{m:02d}" for m in range(1, 13)], "day": [f"{d:02d}" for d in range(1, 32)],
            "time": [f"{h:02d}:00" for h in range(0, 24, 3)],
            "area": [a.lat + 0.125, a.lon - 0.125, a.lat - 0.125, a.lon + 0.125],
        }, fn10)
        ds10 = xr.open_dataset(fn10)
        spd10 = np.sqrt(ds10["u10"] ** 2 + ds10["v10"] ** 2).mean(dim=[d for d in ds10["u10"].dims if d not in ("time", "valid_time")])
        tdim = "valid_time" if "valid_time" in spd10.dims else "time"
        for m in range(1, 13):
            monthly_10m[m].extend(spd10.sel({tdim: spd10[tdim].dt.month == m}).values.ravel().tolist())
    means = tuple(round(float(np.mean(monthly[m])), 1) for m in range(1, 13))
    ks = tuple(round(fit_weibull_k(monthly[m]), 2) for m in range(1, 13))
    mean10 = round(float(np.mean([v for m in monthly_10m for v in monthly_10m[m]])), 1)
    print(f'    "{a.name} ({a.lat:.0f} N {a.lon:.0f} E), {a.level} hPa": {means},')
    print(f"    # Weibull k by month (MLE): {ks}; ERA5 {a.years}, 3-hourly, mean of speed; 10 m annual mean {mean10} m/s")


if __name__ == "__main__":
    main()
