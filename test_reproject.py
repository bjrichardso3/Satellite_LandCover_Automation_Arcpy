from p7_reproject import reproject_folder

input_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_annual"
output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_annual_BNG"

reproject_folder(input_folder=input_folder, output_folder=output_folder, cell_size=50, categorical=True)