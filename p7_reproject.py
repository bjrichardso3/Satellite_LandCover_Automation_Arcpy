#Reprojecting to British National Grid if neccesary

import arcpy
import os

arcpy.env.overwriteOutput = True
arcpy.env.parallelProcessingFactor = "80%"

#Defining function to reproject to British National Grid
def reproject_raster(in_raster, out_raster, cell_size=50, categorical=True):
    resampling = "NEAREST" if categorical else "BILINEAR"

    bng = arcpy.SpatialReference(27700)

    arcpy.management.ProjectRaster(
        in_raster=in_raster,
        out_raster=out_raster,
        out_coor_system=bng,
        resampling_type=resampling,
        cell_size=cell_size
    )

    print(f"Reprojected: {out_raster}")

#Defining function to export reprojected raster
def reproject_folder(input_folder, output_folder, cell_size=50, categorical=True):
    os.makedirs(output_folder, exist_ok=True)

    for f in os.listdir(input_folder):
        if not f.lower().endswith(".tif"):
            continue

        in_raster = os.path.join(input_folder, f)
        out_raster = os.path.join(output_folder, f.replace(".tif", "_BNG.tif"))

        if arcpy.Exists(out_raster):
            print(f"Already exists, skipping: {out_raster}")
            continue

        reproject_raster(in_raster, out_raster, cell_size, categorical)