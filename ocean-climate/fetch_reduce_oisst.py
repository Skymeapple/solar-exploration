import xarray as xr, numpy as np, glob, sys
fs=sorted(glob.glob(sys.argv[1]+"/*.nc")); print(len(fs))
ds=xr.concat([xr.open_dataset(f)[["sst","ice"]].squeeze(drop=True).load() for f in fs], "time")
sst=ds.sst.mean("time"); ice=ds.ice.mean("time")
print(sst.shape, float(sst.min()), float(sst.max()))
w=np.cos(np.deg2rad(sst.lat))
zm=sst.mean("lon")
atl=sst.sel(lon=slice(300,345)).mean("lon")   # 60W-15W mid-Atlantic strip
out=xr.Dataset(dict(sst_zonal_mean=zm, sst_atlantic_60W_15W=atl, ocean_fraction=sst.notnull().mean("lon"),
    ice_fraction_zonal_mean=ice.fillna(0).where(sst.notnull()).mean("lon")))
out.attrs["source"]="NOAA OISST v2.1 (AVHRR-only), 36 daily fields: 15th of each month of 2013, 2016, 2019; s3://noaa-cdr-sea-surface-temp-optimum-interpolation-pds"
out.to_netcdf(sys.argv[2])
print("global mean SST", float((zm*w*out.ocean_fraction).sum()/(w*out.ocean_fraction).sum()))
print(zm.sel(lat=[-60,-40,-20,0,20,40,60],method="nearest").values.round(1), atl.sel(lat=[-40,-20,0,20,40],method="nearest").values.round(1))
