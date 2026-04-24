#Main code body that calls on functions from the other files, runs the pipeline

import sys
import os

from p1_download_satellite import download_satellite
from p2_build_multiband import build_multiband
from p3_cloud_mask import mask_scenes
from p4_indices import process_indices
from p5_classification import classify_folder
from p6_annual_composite import annual_majority
from p7_reproject import reproject_folder
from p8_ascii_export import export_folder

#Defines function for main pipeline workflow
def main(catchment_shp, start_year, end_year):
    base_dir = os.path.abspath(os.getcwd())

    raw_dir = os.path.join(base_dir, "satellite_raw")
    multiband_dir = os.path.join(base_dir, "satellite_multiband")
    masked_dir = os.path.join(base_dir, "satellite_masked")
    temp_dir = os.path.join(base_dir, "temp")
    index_dir = os.path.join(base_dir, "satellite_indices")
    class_dir = os.path.join(base_dir, "satellite_classified")
    annual_dir = os.path.join(base_dir, "satellite_annual")
    bng_dir = os.path.join(base_dir, "satellite_annual_BNG")
    ascii_dir = os.path.join(base_dir, "ascii_outputs")

    for d in [
        raw_dir, multiband_dir, masked_dir, temp_dir,
        index_dir, class_dir, annual_dir, bng_dir,
        ascii_dir,
    ]:
        os.makedirs(d, exist_ok=True)

    print("\n1. Downloading satellite scenes...")
    download_satellite(catchment_shp, raw_dir, start_year, end_year)

    print("\n2. Building multiband rasters...")
    build_multiband(raw_dir, multiband_dir)

    print("\n3. Cloud masking and clipping...")
    mask_scenes(multiband_dir, raw_dir, catchment_shp, masked_dir, temp_dir)

    print("\n4. Computing spectral indices...")
    process_indices(masked_dir, index_dir)

    print("\n5. Classifying scenes...")
    classify_folder(index_dir, class_dir)

    print("\n6. Building annual composites...")
    annual_majority(class_dir, annual_dir)

    print("\n7. Reprojecting to British National Grid...")
    reproject_folder(annual_dir, bng_dir, cell_size=50, categorical=True)

    print("\n8. Exporting ASCII...")
    export_folder(bng_dir, ascii_dir)

    print("\nPipeline complete.")
    print(f"\nFinal ASCII outputs are in:\n{ascii_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python main.py catchment.shp start_year end_year")
        sys.exit(1)

    catchment_shp = sys.argv[1]
    start_year = int(sys.argv[2])
    end_year = int(sys.argv[3])

    main(catchment_shp, start_year, end_year)