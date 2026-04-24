#Exporting to ASCII

import arcpy
import os

arcpy.env.overwriteOutput = True

# Convert raster to ASCII
def raster_to_ascii(in_raster, out_ascii):

    # Ensure environment matches raster
    arcpy.env.snapRaster = in_raster
    arcpy.env.extent = in_raster
    arcpy.env.cellSize = in_raster

    # Ensure integer raster
    int_raster = arcpy.sa.Int(in_raster)

    temp_raster = out_ascii.replace(".asc", "_tmp.tif")
    int_raster.save(temp_raster)

    arcpy.conversion.RasterToASCII(temp_raster, out_ascii)

    # Cleanup temp file
    if arcpy.Exists(temp_raster):
        arcpy.management.Delete(temp_raster)

    print(f"Exported ASCII: {out_ascii}")


# Export entire folder
def export_folder(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    for f in os.listdir(input_folder):
        if not f.lower().endswith(".tif"):
            continue

        in_raster = os.path.join(input_folder, f)
        out_ascii = os.path.join(output_folder, f.replace(".tif", ".asc"))

        if arcpy.Exists(out_ascii):
            print(f"Already exists, skipping: {out_ascii}")
            continue

        raster_to_ascii(in_raster, out_ascii)