from p5_classification import classify_folder

# INPUT: indices output
index_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_indices"

# OUTPUT: classification results
output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_classified"

classify_folder(index_folder, output_folder)