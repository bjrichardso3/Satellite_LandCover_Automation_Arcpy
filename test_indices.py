import os
from p4_indices import process_indices

# INPUT: output from cloud masking step
input_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_masked"

# OUTPUT: indices folder
output_folder = r"C:\ArcGIS_Projects\Landsat Automation\satellite_indices"

process_indices(input_folder, output_folder)

print("TEST COMPLETE")