#Cloud and water masking for Landsat and Sentinal multiband rasters

"""
Input:
    multiband/
        SCENE_SR.tif
    satellite_raw/
        SCENE/
            SCENE_QA_PIXEL.tif   OR   SCENE_SCL.tif

Output:
    masked/
        SCENE_masked.tif
"""

import arcpy
from arcpy.sa import *
import os

arcpy.env.overwriteOutput = True
arcpy.env.parallelProcessingFactor = "80%"
arcpy.CheckOutExtension("Spatial")

# Landsat QA_PIXEL bitmask:
# Dilated cloud = bit 1  = 2
# Cirrus        = bit 2  = 4
# Cloud         = bit 3  = 8
# Cloud shadow  = bit 4  = 16
# Snow          = bit 5  = 32
# Water         = bit 7  = 128

# Mask excludes cloud, shadow, cirrus, dilated cloud, water
LANDSAT_BITMASK = 2 + 4 + 8 + 16 + 128   # = 158

# Sentinel-2 Scene Classification Layer (SCL) classes to mask
# 0 = No data
# 1 = Saturated/defective
# 3 = Cloud shadow
# 8 = Cloud medium probability
# 9 = Cloud high probability
# 10 = Thin cirrus
# 11 = Snow/ice
SENTINEL_MASK_CLASSES = [0, 1, 3, 8, 9, 10, 11]

def is_valid_raster(raster_path):
    try:
        if not os.path.exists(raster_path):
            return False
        desc = arcpy.Describe(raster_path)
        return hasattr(desc, "spatialReference")
    except:
        return False

#Defining function to discern sensor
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


#Defining function to discern associated QA raster
def get_mask_raster(scene_name, sensor_type, raw_root):
    scene_folder = os.path.join(raw_root, scene_name)

    if sensor_type.startswith("landsat"):
        path = os.path.join(scene_folder, f"{scene_name}_qa_pixel.tif")
    elif sensor_type == "sentinel-2":
        path = os.path.join(scene_folder, f"{scene_name}_SCL.tif")
    else:
        return None

    if is_valid_raster(path):
        return path
    else:
        return None

#Defining function to build mask for landsat
def build_landsat_mask(mask_raster):
    qa = Raster(mask_raster)
    return BitwiseAnd(qa, LANDSAT_BITMASK) > 0

#Defining function to build mask for sentinal
def build_sentinel_mask(mask_raster, temp_folder, scene_name):
    # Resample SCL to 30m
    resampled_scl_path = os.path.join(temp_folder, f"{scene_name}_SCL_30m.tif")

    if not arcpy.Exists(resampled_scl_path):
        arcpy.management.Resample(
            in_raster=mask_raster,
            out_raster=resampled_scl_path,
            cell_size=30,
            resampling_type="NEAREST"
        )

    scl = Raster(resampled_scl_path)

    mask = None
    for cls in SENTINEL_MASK_CLASSES:
        class_mask = (scl == cls)
        mask = class_mask if mask is None else (mask | class_mask)

    return mask

#Defining function to apply surface reflectance scaling
def scale_band(band_raster, sensor_type):
    if sensor_type.startswith("landsat"):
        scaled = (Float(band_raster) * 0.0000275) - 0.2
        return Con(scaled < 0, 0, Con(scaled > 1, 1, scaled))

    elif sensor_type == "sentinel-2":
        scaled = Float(band_raster) / 10000.0
        return Con(scaled < 0, 0, Con(scaled > 1, 1, scaled))

    else:
        return Float(band_raster)

#Defining function to reproject the boundary to align with raster spatial reference
def project_boundary_if_needed(boundary_fc, target_sr, temp_folder):
    projected_boundary = os.path.join(temp_folder, "catchment_projected.shp")

    if arcpy.Exists(projected_boundary):
        return projected_boundary

    print("Projecting catchment boundary to match raster coordinate system...")
    arcpy.management.Project(boundary_fc, projected_boundary, target_sr)
    return projected_boundary


#Defining function to mask scenes
def mask_scenes(multiband_folder, raw_root, catchment_boundary, out_folder, temp_folder):

    os.makedirs(out_folder, exist_ok=True)
    os.makedirs(temp_folder, exist_ok=True)

    arcpy.env.workspace = multiband_folder
    rasters = arcpy.ListRasters("*.tif")

    if not rasters:
        raise RuntimeError("No multiband rasters found.")

    # Get reference raster for alignment
    ref_raster = os.path.join(multiband_folder, rasters[0])
    ref_sr = arcpy.Describe(ref_raster).spatialReference

    catchment_projected = project_boundary_if_needed(
        catchment_boundary,
        ref_sr,
        temp_folder
    )

    processed = 0
    skipped = 0

    for raster_name in rasters:

        try:
            raster_path = os.path.join(multiband_folder, raster_name)
            scene_name = raster_name.replace("_SR.tif", "").replace(".tif", "")

            sensor_type = get_sensor_type(scene_name)

            if sensor_type == "unknown":
                print(f"Skipping {scene_name}: unknown sensor")
                skipped += 1
                continue

            out_path = os.path.join(out_folder, f"{scene_name}_masked.tif")

            if arcpy.Exists(out_path):
                print(f"Already processed: {scene_name}")
                skipped += 1
                continue

            mask_raster_path = get_mask_raster(scene_name, sensor_type, raw_root)

            if mask_raster_path is None:
                print(f"Skipping {scene_name}: invalid or missing QA/SCL raster")
                skipped += 1
                continue

            print(f"Processing {scene_name} ({sensor_type})")

            # Build mask
            try:
                if sensor_type.startswith("landsat"):
                    mask_condition = build_landsat_mask(mask_raster_path)
                else:
                    mask_condition = build_sentinel_mask(mask_raster_path, temp_folder, scene_name)
            except Exception as e:
                print(f"Skipping {scene_name}: mask creation failed -> {e}")
                skipped += 1
                continue

            desc = arcpy.Describe(raster_path)
            band_count = len(desc.children)

            masked_bands = []

            for i in range(1, band_count + 1):

                band_layer = f"{scene_name}_b{i}"

                arcpy.management.MakeRasterLayer(
                    raster_path,
                    band_layer,
                    band_index=i
                )

                band_path = os.path.join(temp_folder, f"{scene_name}_B{i}.tif")
                arcpy.management.CopyRaster(band_layer, band_path)

                band = Raster(band_path)

                masked = SetNull(mask_condition, band)

                masked_path = os.path.join(temp_folder, f"{scene_name}_B{i}_masked.tif")
                masked.save(masked_path)

                final = scale_band(masked_path, sensor_type)

                final_path = os.path.join(temp_folder, f"{scene_name}_B{i}_final.tif")
                final.save(final_path)

                masked_bands.append(final_path)

            arcpy.management.CompositeBands(masked_bands, out_path)

            for f in masked_bands:
                if arcpy.Exists(f):
                    arcpy.management.Delete(f)

            print(f"Saved: {out_path}")
            processed += 1
        
        except Exception as e:
            print(f"Skipping {raster_name}: unexpected error -> {e}")
            skipped += 1
            continue

    print("\nCloud masking complete")
    print(f"Processed: {processed}")
    print(f"Skipped: {skipped}")

    arcpy.CheckInExtension("Spatial")
