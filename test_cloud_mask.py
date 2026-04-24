from p3_cloud_mask import mask_scenes

multiband_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_multiband"
raw_root = r"C:\ArcGIS_Projects\Landsat Automation\satellite_raw"
catchment_boundary = r"C:\ArcGIS_Projects\Coalburn Mini Project\Data\coalburn-catch.shp"

output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_masked"
temp_folder = r"C:\ArcGIS_Projects\Landsat Automation\temp"

mask_scenes(
    multiband_folder,
    raw_root,
    catchment_boundary,
    output_folder,
    temp_folder
)