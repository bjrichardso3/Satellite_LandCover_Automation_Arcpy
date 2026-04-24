from p6_annual_composite import annual_majority

# INPUT: classification output
classified_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_classified"

# OUTPUT: annual composites
output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_annual"

annual_majority(classified_folder, output_folder)