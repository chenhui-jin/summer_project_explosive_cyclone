# Data directory overview

## `raw/SEP2016`
This dataset contains NetCDF output for a September 2016 explosive cyclone case.

Files are organised by daily timestamp, model configuration, and diagnostic output streams.

| Item | Description |
| --- | --- |
| Available daily directories | `20160927T0000Z`, `20160928T0000Z`, `20160929T0000Z` |
| Model configurations | `GAL9`, `RAL3P3` |
| Horizontal grid spacing | `12 km`, `5 km` |



### How data is orgnised

```text
raw/SEP2016/
├── 20160927T0000Z/
│   ├── Flagship_ERA5to1km_12km_GAL9/
│   │   ├── CLDRAD/
│   │   ├── MDL/
│   │   ├── PRS/
│   │   ├── SLV/
│   │   ├── SPEC/
│   │   └── TRACER/
│   └── Flagship_ERA5to1km_5km_RAL3P3/
│       └── [same six output streams]
├── 20160928T0000Z/
│   └── [same configuration and output-stream structure]
└── 20160929T0000Z/
    └── [same configuration and output-stream structure]
```

### Diagnostic output streams

| Directory | Content |
| --- | --- |
| `CLDRAD` | Cloud, hydrometeor, rainfall and radar reflectivity |
| `MDL` | Model-level thermodynamic, wind, pressure |
| `PRS` | Pressure-level temperature, wind, humidity, geopotential height and potential vorticity |
| `SLV` | Single-level, surface, land and time-averaged variables |
| `SPEC` | High-temporal-frquency surface, cloud, precipitation and weather variables |
| `TRACER` | Diabatic tracers |


### Variable inventory

Each stream lists one variable per line. Scroll within a box to view the full list.

#### `CLDRAD`

<pre style="max-height: 180px; overflow: auto;"><code>area_cld_frac
cld_ice
cld_water
ice_cld_frac
lqd_cld_frac
radar_refl_1km
radar_refl_total
rain</code></pre>
**12 km GAL9 only (1):** `n_cld_droplets`

**5 km RAL3P3 only (2):** `cloud_ice`, `graupel`

#### `MDL`

<pre style="max-height: 180px; overflow: auto;"><code>air_temp
grad_r_number
height_rho
height_theta
p_half
pressure
spec_hum
theta
turb_ke
vertical_wnd
wnd_ucmp
wnd_vcmp</code></pre>

#### `PRS`

<pre style="max-height: 180px; overflow: auto;"><code>air_temp
geop_ht
pot_vor
relhum
relhum_ice
vertical_wnd
wnd_ucmp
wnd_vcmp</code></pre>

#### `SLV`

<pre style="max-height: 180px; overflow: auto;"><code>av_abl_ht
av_accum_evap
av_cs_dsfc_lw_flx
av_cs_dsfc_sw_flx
av_cs_usfc_sw_flx
av_evap_sea
av_ht_flx_soil1
av_lat_hflx
av_lwsfcdown
av_mslp
av_netlwsfc
av_netswsfc
av_olr
av_oswrad_flx
av_qsair_scrn
av_sens_hflx
av_sfc_sw_dif
av_sfc_sw_dir
av_swirrtop
av_swsfcdown
av_temp_scrn
av_ttl_cld
av_uwnd10m
av_uwnd_strs
av_vwnd10m
av_vwnd_strs
av_wndgust10m
canopy_wtr_cont
cld_base_gt0p1
cld_base_gt1p5
cld_base_gt2p5
cld_base_gt3p5
cld_base_gt4p5
cld_base_gt5p5
cld_base_gt6p5
cld_base_gt7p9
dewpt_scrn
fog_fraction
fric_vel
lnd_mask
max_temp_scrn
min_temp_scrn
prob_vis_1km_ppt
prob_vis_5km_ppt
roughness_len_after_dt
seaice
snow_amt_lnd
soil_mois
soil_mois_cont
soil_temp
topog
uwnd_strs
vis_conv_pptn
vis_ls_pptn
vis_precip
vis_prob
visibility
vwnd_strs</code></pre>

#### `SPEC`

<pre style="max-height: 180px; overflow: auto;"><code>abl_ht
aero_r
av_rate_ls_rain
av_rate_ls_snow
dewpt_scrn
hi_cld
low_cld
max_wndgust10m
maxcol_refl
mid_cld
mslp
pressure
qsair_scrn
sfc_pres
sfc_temp
spec_hum
temp_scrn
tiles_coeffs_ratio
tiles_pot_et
tiles_r_evap
ttl_cld
ttl_col_dry_mass
ttl_col_qcf
ttl_col_qcl
ttl_col_wet_mass
uwnd10m
vwnd10m
wndgust10m</code></pre>

#### `TRACER`

<pre style="max-height: 180px; overflow: auto;"><code>av_depsilon_I
av_dpv_PC2c
av_dpv_bl
av_dpv_conv
av_dpv_gwd
av_dpv_lw
av_dpv_mass
av_dpv_mic
av_dpv_ph1
av_dpv_sol
av_dpv_sw
av_dpv_tot
av_dtheta_bl
av_dtheta_conv
av_dtheta_lw
av_dtheta_mic
av_dtheta_sw
av_exner_pressure
av_pv0
av_pv_theta
av_theta
av_theta0</code></pre>

---
