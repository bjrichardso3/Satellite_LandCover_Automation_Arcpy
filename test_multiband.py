from p2_build_multiband import build_multiband

# Input = output from download script
input_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_raw"

# Output = new folder for multiband rasters
output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_multiband"

build_multiband(input_folder, output_folder)