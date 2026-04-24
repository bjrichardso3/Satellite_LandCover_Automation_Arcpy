#Computes NDVI and NBR from masked multiband rasters

import arcpy
from arcpy.sa import *
import os

arcpy.env.overwriteOutput = True
arcpy.env.parallelProcessingFactor = "80%"
arcpy.CheckOutExtension("Spatial")


BAND_ORDER = {
    "landsat-7":  ["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B7"],
    "landsat-8":  ["SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
    "landsat-9":  ["SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
    "sentinel-2": ["B02", "B03", "B04", "B08", "B11", "B12"]
}


def get_sensor_type(scene_name):
    name_upper = scene_name.upper()

    if "LC08" in name_upper or "LANDSAT_8" in name_upper:
        return "landsat-8"
    elif "LC09" in name_upper or "LANDSAT_9" in name_upper:
        return "landsat-9"
    elif "LE07" in name_upper or "LANDSAT_7" in name_upper:
        return "landsat-7"
    elif "S2A" in name_upper or "S2B" in name_upper or "SENTINEL" in name_upper:
        return "sentinel-2"
    else:
        return "unknown"

#Defining function to connect image to band order based on sensor type
def get_band_map(sensor_type):
    if sensor_type not in BAND_ORDER:
        raise ValueError(f"Unsupported sensor type: {sensor_type}")

    return {band_name: i + 1 for i, band_name in enumerate(BAND_ORDER[sensor_type])}

#Defining function to extract band number from file path
def get_band(multiband_path, band_num):
    return Raster(multiband_path + f"\\Band_{band_num}")

#Defining function to safely calculate normalized difference (does not fail with divide by 0)
def safe_nd(a, b):
    numerator = Float(a) - Float(b)
    denominator = Float(a) + Float(b)

    return Divide(numerator, Con(denominator == 0, 1, denominator)) 
# Usually with reflectance data, a divide by zero occurs when both a and b = 0, so changing the denominator to 1 would result in 0/1, or 0. 
# It is unlikely to have a and b values that are the same in magnitude and opposite in direction when dealing with reflectance (values are scaled between 0 and 1)

#Defining Function to Calculate NDVI
def calculate_ndvi(multiband_path, sensor_type):
    band_map = get_band_map(sensor_type)

    if sensor_type.startswith("landsat"):
        red = get_band(multiband_path, band_map["SR_B4"])
        nir = get_band(multiband_path, band_map["SR_B5"])
    else:
        red = get_band(multiband_path, band_map["B04"])
        nir = get_band(multiband_path, band_map["B08"])

    return safe_nd(nir, red)

#Defining function to calculate Normalized Burn Ratio
def calculate_nbr(multiband_path, sensor_type):
    band_map = get_band_map(sensor_type)

    if sensor_type.startswith("landsat"):
        nir = get_band(multiband_path, band_map["SR_B5"])
        swir2 = get_band(multiband_path, band_map["SR_B7"])
    else:
        nir = get_band(multiband_path, band_map["B08"])
        swir2 = get_band(multiband_path, band_map["B12"])

    return safe_nd(nir, swir2)

#Defining function to calculate NDWI. Is this needed, as water should have been removed in the cloud mask step?
def calculate_ndwi(multiband_path, sensor_type):
    band_map = get_band_map(sensor_type)

    if sensor_type.startswith("landsat"):
        green = get_band(multiband_path, band_map["SR_B3"])
        nir = get_band(multiband_path, band_map["SR_B5"])
    else:
        green = get_band(multiband_path, band_map["B03"])
        nir = get_band(multiband_path, band_map["B08"])

    return safe_nd(green, nir)

#Defining function to apply indices to each scene
def process_indices(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    arcpy.env.workspace = input_folder
    rasters = arcpy.ListRasters("*.tif")

    if not rasters:
        raise RuntimeError("No masked rasters found in input_folder.")

    processed = 0
    skipped = 0

    for raster_name in rasters:
        raster_path = os.path.join(input_folder, raster_name)
        scene_name = raster_name[:-11] if raster_name.endswith("_masked.tif") else os.path.splitext(raster_name)[0]

        sensor_type = get_sensor_type(scene_name)
        if sensor_type == "unknown":
            print(f"Skipping {scene_name}: unknown sensor")
            skipped += 1
            continue

        ndvi_out = os.path.join(output_folder, f"{scene_name}_NDVI.tif")
        nbr_out = os.path.join(output_folder, f"{scene_name}_NBR.tif")
        ndwi_out = os.path.join(output_folder, f"{scene_name}_NDWI.tif")

        if arcpy.Exists(ndvi_out) and arcpy.Exists(nbr_out) and arcpy.Exists(ndwi_out):
            print(f"Already processed, skipping: {scene_name}")
            skipped += 1
            continue

        print(f"Computing indices for {scene_name} ({sensor_type})")

        ndvi = calculate_ndvi(raster_path, sensor_type)
        nbr = calculate_nbr(raster_path, sensor_type)
        ndwi = calculate_ndwi(raster_path, sensor_type)

        ndvi.save(ndvi_out)
        nbr.save(nbr_out)
        ndwi.save(ndwi_out)

        processed += 1

    print("\nIndex computation complete")
    print(f"Processed: {processed}")
    print(f"Skipped: {skipped}")

    arcpy.CheckInExtension("Spatial")