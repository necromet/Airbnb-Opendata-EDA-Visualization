from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import duckdb

from listing_analysis import room_mix
from prepare_data import clean_listings, prepare_database


class PreparationTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "source.csv"
        self.database = Path(directory.name) / "airbnb.db"
        self.source.write_text(
            "id,host id,neighbourhood group,room type,availability 365,minimum nights,"
            "price,service fee,instant_bookable,reviews per month,license\n"
            '1,10,manhatan,Entire home/apt,-8,-2,"$1,000",$100,true,2,\n'
            '1,10,manhatan,Entire home/apt,-8,-2,"$1,000",$100,true,2,\n'
            "2,10,Manhattan,Private room,366,0,$100,$20,false,,\n"
            "3,11,brookln,Private room,365,1,$100,$20,,1,\n"
        )

    def test_pipeline_deduplicates_and_preserves_missing_and_invalid_counts(self):
        quality = prepare_database(self.source, self.database)
        self.assertEqual(quality["duplicate_rows"], 1)
        self.assertEqual(quality["unique_listings"], 3)
        self.assertEqual(quality["missing_reviews_per_month"], 1)
        self.assertEqual(quality["invalid_availability"], 2)
        self.assertEqual(quality["invalid_minimum_nights"], 2)
        with duckdb.connect(str(self.database), read_only=True) as conn:
            rows = conn.execute("""
                SELECT id, neighbourhood_group, availability_365, availability_invalid,
                       minimum_nights, price, instant_bookable FROM airbnb_data ORDER BY id
            """).fetchall()
        self.assertEqual(rows, [
            (1, "Manhattan", None, True, None, 1000.0, True),
            (2, "Manhattan", None, True, None, 100.0, False),
            (3, "Brooklyn", 365, False, 1, 100.0, None),
        ])

    def test_conflicting_listing_id_keeps_previous_database(self):
        prepare_database(self.source, self.database)
        with self.source.open("a") as source:
            source.write("1,11,Queens,Private room,18,2,$100,$20,true,1,\n")
        with self.assertRaisesRegex(ValueError, "one row per listing ID"):
            prepare_database(self.source, self.database)
        with duckdb.connect(str(self.database), read_only=True) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM airbnb_data").fetchone(), (3,))

    def test_room_share_uses_the_full_borough_denominator(self):
        listings, _ = clean_listings(self.source)
        mix = room_mix(listings).set_index(["borough", "room_type"])
        self.assertEqual(mix.loc[("Manhattan", "Private room"), "share"], 0.5)
        self.assertEqual(mix.loc[("Brooklyn", "Private room"), "share"], 1.0)
