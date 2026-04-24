from p1_download_satellite import download_satellite

catchment = r"C:\ArcGIS_Projects\Coalburn Mini Project\Data\coalburn-catch.shp"   # update this path
out_dir = r"satellite_raw"

download_satellite(
    catchment_shp=catchment,
    out_dir=out_dir,
    start_year=2020,
    end_year=2020
)