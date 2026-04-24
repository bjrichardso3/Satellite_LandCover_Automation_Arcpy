#Automatically downloads Landsat (7,8,9) and Sentinal-2 Surface Reflectance scenes intersecting a catchment boundary.
#Uses Microsoft Planetary STAC API

#Importing packages
import geopandas as gpd
from pystac_client import Client
import planetary_computer
import requests
import os

#Importing band configurations
from config import COLLECTIONS
from config import LANDSAT_BAND_MAP

#Defining Download Landsat Function with parameters of catchment shapefile, output directory, start year, and end year
def download_satellite(catchment_shp, out_dir, start_year, end_year):
    os.makedirs(out_dir, exist_ok=True)

    # Load catchment and get bounding box
    catchment = gpd.read_file(catchment_shp)

    # Ensure CRS is defined
    if catchment.crs is None:
        raise ValueError("Input shapefile has no CRS defined")

    # Reproject to WGS84 (required by STAC API)
    catchment = catchment.to_crs(epsg=4326)

    # Bounding box in lat/ lon (in WGS versus BNG)
    bbox = catchment.total_bounds  # (minx, miny, maxx, maxy)

    print("Bounding box (WGS84):", bbox)

    # Open Planetary Computer STAC catalog
    catalog = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")

    # Search across all collections and constrains to summer months
    all_items = []

    for year in range(start_year, end_year + 1):

        print(f"\nSearching year: {year}")

        search = catalog.search(
            collections=["landsat-c2-l2", "sentinel-2-l2a"],
            bbox=bbox,
            datetime=f"{year}-06-01/{year}-06-20" #altered this to test a smaller set of images (in a normal run would want this to be 06-01 through 08-31)
        )
        year_items = (list(search.items()))
        print(f"{len(year_items)} scenes found")

        all_items.extend(year_items)

    print(f"\nTotal scenes collected: {len(all_items)}")

    for item in all_items:
        
        signed_item = planetary_computer.sign(item)
        
        scene_id = item.id
        collection_id = item.collection_id

        if collection_id not in COLLECTIONS:
            print(f"Skipping unknown collection: {collection_id}")
            continue

        if collection_id == "landsat-c2-l2":
            platform = item.properties.get("platform")
            
            if platform not in LANDSAT_BAND_MAP:
                print(f"Unknown Landsat platform: {platform}")
                continue
            
            bands = LANDSAT_BAND_MAP[platform]["bands"]

        else:
            bands = COLLECTIONS[collection_id]["bands"]

        scene_dir = os.path.join(out_dir, scene_id)
        os.makedirs(scene_dir, exist_ok=True)

        for band in bands:
            if band not in signed_item.assets:
                print(f"{scene_id}: missing asset {band}")
                continue

            asset = signed_item.assets[band]
            url = asset.href
            outfile = os.path.join(scene_dir, f"{scene_id}_{band}.tif")

            if not os.path.exists(outfile): #checking to see if the file already exists (if it does, it skips rather than overwrites)
                try:
                    r = requests.get(url, stream=True)

                    # Check response
                    if r.status_code != 200:
                        print(f"Failed ({r.status_code}): {outfile}")
                        continue

                    # Check content type
                    content_type = r.headers.get("Content-Type", "")
                    if not any(x in content_type.lower() for x in ["tiff", "image", "octet-stream"]):
                        print(f"Invalid file type for {outfile} (Content-Type: {content_type})")
                        continue

                    # Save file
                    with open(outfile, "wb") as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            f.write(chunk)

                    # Check file size
                    if os.path.getsize(outfile) < 10000:
                        print(f"Corrupt download (too small): {outfile}")
                        os.remove(outfile)
                        continue

                    print(f"Downloaded {outfile}")
                except Exception as e:
                    print(f"Failed to download {outfile}: {e}")

    # Example usage
    # catchment_shp = "catchment_boundary.shp"
    # out_dir = "satellite_downloads"
    # start_year = 2020
    # end_year = 2021

    # download_satellite(catchment_shp, out_dir, start_year, end_year)