#Common configuration that is able to be drawn on by other scripts

COLLECTIONS = {
    "landsat-c2-l2": {
        "sensor": "landsat"
    },
    "sentinel-2-l2a": {
        "sensor": "sentinel-2",
        "bands": ["B02", "B03", "B04", "B08", "B11", "B12", "SCL"]
    }
}


LANDSAT_BAND_MAP = {
    "landsat-7": {
        "bands": ["blue", "green", "red", "nir08", "swir16", "swir22", "qa_pixel"]
    },
    "landsat-8": {
        "bands": ["blue", "green", "red", "nir08", "swir16", "swir22", "qa_pixel"]
    },
    "landsat-9": {
        "bands": ["blue", "green", "red", "nir08", "swir16", "swir22", "qa_pixel"]
    }
}