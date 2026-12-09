from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
SOURCE_PATH = PROJECT_DIR / "Airbnb_Open_Data.csv"
DATABASE_PATH = PROJECT_DIR / "airbnb.db"
DATA_VERSION = 1


def remove_dollar_sign(value):
    if pd.isna(value):
        return value
    if isinstance(value, str):
        return float(value.replace("$", "").replace(",", "").replace(" ", ""))
    return float(value)


def clean_listings(source: Path) -> tuple[pd.DataFrame, dict[str, int]]:
    raw = pd.read_csv(source, low_memory=False)
    listings = raw.drop_duplicates().reset_index(drop=True)
    listings.columns = listings.columns.str.lower().str.replace(" ", "_").str.replace(".", "", regex=False)
    if listings.empty or listings["id"].isna().any() or listings["id"].duplicated().any():
        raise ValueError("Expected a nonempty dataset with one row per listing ID after deduplication.")

    listings = listings.drop(columns="license")
    listings["neighbourhood_group"] = listings["neighbourhood_group"].replace({
        "manhatan": "Manhattan",
        "brookln": "Brooklyn",
    })
    for column in ("price", "service_fee"):
        listings[column] = listings[column].map(remove_dollar_sign)
    listings["instant_bookable"] = (
        listings["instant_bookable"].astype("string").str.lower()
        .map({"true": True, "false": False}).astype("boolean")
    )

    availability = listings["availability_365"]
    invalid_availability = availability.notna() & ~availability.between(0, 365)
    invalid_minimum_nights = listings["minimum_nights"] < 1
    listings["availability_invalid"] = invalid_availability
    listings["availability_365"] = availability.mask(invalid_availability)
    listings["minimum_nights"] = listings["minimum_nights"].mask(invalid_minimum_nights)

    quality = {
        "data_version": DATA_VERSION,
        "source_rows": len(raw),
        "duplicate_rows": len(raw) - len(listings),
        "unique_listings": len(listings),
        "missing_borough": int(listings["neighbourhood_group"].isna().sum()),
        "missing_reviews_per_month": int(listings["reviews_per_month"].isna().sum()),
        "invalid_availability": int(invalid_availability.sum()),
        "missing_availability": int(availability.isna().sum()),
        "invalid_minimum_nights": int(invalid_minimum_nights.sum()),
    }
    return listings, quality


def prepare_database(source: Path = SOURCE_PATH, destination: Path = DATABASE_PATH) -> dict[str, int]:
    listings, quality = clean_listings(source)
    quality_report = pd.DataFrame([quality])
    # Complete the build before replacing the dashboard's previous database.
    with TemporaryDirectory(dir=destination.parent, prefix=".airbnb-build-") as directory:
        pending_database = Path(directory) / destination.name
        with duckdb.connect(str(pending_database)) as conn:
            conn.register("cleaned_listings", listings)
            conn.register("quality_report", quality_report)
            conn.execute("CREATE TABLE airbnb_data AS SELECT * FROM cleaned_listings")
            conn.execute("ALTER TABLE airbnb_data ADD PRIMARY KEY (id)")
            conn.execute("CREATE TABLE data_quality AS SELECT * FROM quality_report")
        pending_database.replace(destination)
    return quality


if __name__ == "__main__":
    audit = prepare_database()
    print(
        f'Prepared {audit["unique_listings"]:,} unique listings in {DATABASE_PATH.name} '
        f'from {audit["source_rows"]:,} rows. Removed {audit["duplicate_rows"]:,} duplicates '
        f'and flagged {audit["invalid_availability"]:,} invalid availability values.'
    )
