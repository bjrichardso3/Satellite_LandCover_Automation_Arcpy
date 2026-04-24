#Combines Landsat/ Sentinal bands into multiband rasters
import arcpy
import os
from config import COLLECTIONS

arcpy.env.overwriteOutput = True

# Define bands per collection (matches download script)
BAND_ORDER = {
    "landsat-8":  ["blue", "green", "red", "nir08", "swir16", "swir22"],
    "landsat-9":  ["blue", "green", "red", "nir08", "swir16", "swir22"],
    "landsat-7":  ["blue", "green", "red", "nir08", "swir16", "swir22"],
    "sentinel-2": ["B02", "B03", "B04", "B08", "B11", "B12", "SCL"]
}

# Validate raster before processing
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

#Defining function to build a multiband raster
def build_multiband(input_folder, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    scene_dirs = [
        os.path.join(input_folder, d)
        for d in os.listdir(input_folder)
        if os.path.isdir(os.path.join(input_folder, d))
    ]

    for scene_dir in scene_dirs:
        scene_name = os.path.basename(scene_dir)
        sensor_type = get_sensor_type(scene_name)

        if sensor_type not in BAND_ORDER:
            print(f"Skipping {scene_name}: unknown sensor")
            continue

        ordered_bands = BAND_ORDER[sensor_type]
        resampled_list = []

        print(f"\nProcessing scene: {scene_name}")

        for band in ordered_bands:
            band_file = os.path.join(scene_dir, f"{scene_name}_{band}.tif")

            if not os.path.exists(band_file):
                print(f"Missing {band_file}")
                continue

            if not is_valid_raster(band_file):
                print(f"Invalid raster (skipping): {band_file}")
                continue

            # Define resampled output path
            resampled_band = os.path.join(scene_dir, f"{scene_name}_{band}_30m.tif")

            if arcpy.Exists(resampled_band):
                resampled_list.append(resampled_band)
                continue

            # Resample to 30m (for consistency between landsat and all sentinel bands (some of which are at 10 m and others are at 20 m))
            try:
                arcpy.management.Resample(
                    in_raster=band_file,
                    out_raster=resampled_band,
                    cell_size=30,
                    resampling_type="BILINEAR"
                )

                resampled_list.append(resampled_band)

            except Exception as e:
                print(f"Resample failed for {band_file}: {e}")
                continue

        if not resampled_list:
            print(f"No valid bands found for {scene_name}")
            continue

        # Require full band set
        expected_band_count = len(ordered_bands)

        if len(resampled_list) < expected_band_count:
            print(f"Skipping {scene_name}: incomplete bands ({len(resampled_list)}/{expected_band_count})")
            continue

        out_raster = os.path.join(output_folder, f"{scene_name}_SR.tif")
        
        try:
            arcpy.management.CompositeBands(resampled_list, out_raster)
            print(f"Created multiband raster: {out_raster}")

        except Exception as e:
            print(f"Composite failed for {scene_name}: {e}")
            continue

    print("\nMultiband creation complete")


    # Example usage
    # input_folder = "satellite_downloads"
    # output_folder = "multiband_rasters"

    # build_multiband(input_folder, output_folder)