#Builds annual composite from land cover classified rasters (uses majority method)

import arcpy
from arcpy.sa import *
import os
from collections import defaultdict

arcpy.env.overwriteOutput = True
arcpy.env.parallelProcessingFactor = "80%"
arcpy.CheckOutExtension("Spatial")

#Defines function to extract year from file name
def extract_year(filename):
    name = filename.replace(".tif", "")

    parts = name.split("_")

    for p in parts:
        # Landsat format: 20200616
        if len(p) == 8 and p.isdigit():
            return p[:4]

        # Sentinel format: 20200601T113331
        if len(p) >= 8 and p[:8].isdigit():
            return p[:4]

    return None

#Defines function to define annual composite based on majority
def annual_majority(classified_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    arcpy.env.workspace = classified_folder
    rasters = arcpy.ListRasters("*.tif")

    if not rasters:
        raise RuntimeError("No classified rasters found in classified_folder.")

    groups = defaultdict(list)

    for r in rasters:
        year = extract_year(r)
        if year:
            groups[year].append(os.path.join(classified_folder, r))
        else:
            print(f"Could not extract year from: {r}")

    processed = 0

    for year, raster_list in sorted(groups.items()):
        out_path = os.path.join(output_folder, f"classification_{year}.tif")

        if arcpy.Exists(out_path):
            print(f"Already exists, skipping: {out_path}")
            continue

        print(f"Building annual majority composite for {year} ({len(raster_list)} scenes)")

        # Enforce alignment using first raster
        ref = Raster(raster_list[0])
        arcpy.env.snapRaster = ref
        arcpy.env.extent = ref
        arcpy.env.cellSize = ref
        arcpy.env.outputCoordinateSystem = arcpy.Describe(ref).spatialReference

        annual = CellStatistics(raster_list, "MAJORITY", "DATA")
        annual.save(out_path)

        processed += 1

    print("\nAnnual compositing complete")
    print(f"Annual composites created: {processed}")

    arcpy.CheckInExtension("Spatial")