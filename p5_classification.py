#Creates land cover classification from indices (discretizes/ categorizes the continuous measurements of the indices)

import arcpy
from arcpy.sa import *
import os

arcpy.env.overwriteOutput = True
arcpy.env.parallelProcessingFactor = "80%"
arcpy.CheckOutExtension("Spatial")

#Defining function to classify a scene into land cover categories
def classify_scene(ndvi_path, ndwi_path, nbr_path, out_path):
    ndvi = Raster(ndvi_path)
    ndwi = Raster(ndwi_path)
    nbr = Raster(nbr_path)

    arcpy.env.snapRaster = ndvi
    arcpy.env.extent = ndvi
    arcpy.env.cellSize = ndvi
    arcpy.env.outputCoordinateSystem = arcpy.Describe(ndvi).spatialReference

    lc = Con(ndwi > 0.3, 8,  # Water
        Con(nbr < 0.2, 2,   # Burned / logged/ Barren
        Con(ndvi > 0.6, 4,  # Forest
        Con((ndvi > 0.3) & (ndvi <= 0.6), 3,  # Grassland/ Agriculture
        Con((ndvi > 0.0) & (ndvi <= 0.3), 6, 0)))))  #Shrubs/ Sparse vegetation (else 0)

    lc.save(out_path)

#Defining function to check to see if ndvi, ndwi, and nbr are correctly generated for a scene, then applying the classification scheme (looping through each file)
def classify_folder(index_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    files = os.listdir(index_folder)
    ndvi_files = [f for f in files if f.endswith("_NDVI.tif")]

    processed = 0
    skipped = 0

    for f in ndvi_files:
        scene = f.replace("_NDVI.tif", "")
        ndvi = os.path.join(index_folder, f)
        ndwi = os.path.join(index_folder, f"{scene}_NDWI.tif")
        nbr = os.path.join(index_folder, f"{scene}_NBR.tif")
        out_class = os.path.join(output_folder, f"{scene}_LC.tif")

        if not (os.path.exists(ndwi) and os.path.exists(nbr)):
            print(f"Missing indices for {scene}, skipping")
            skipped += 1
            continue

        if arcpy.Exists(out_class):
            print(f"Already classified, skipping: {scene}")
            skipped += 1
            continue

        print(f"Classifying {scene}")
        classify_scene(ndvi, ndwi, nbr, out_class)
        processed += 1

    print("\nClassification complete")
    print(f"Processed: {processed}")
    print(f"Skipped: {skipped}")

    arcpy.CheckInExtension("Spatial")
