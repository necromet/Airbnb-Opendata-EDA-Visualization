from unittest import TestCase

from streamlit.testing.v1 import AppTest


class SupplyFilterTests(TestCase):
    def test_room_filter_handles_boroughs_without_the_room_type(self):
        app = AppTest.from_string("""
import pandas as pd

from dashboard.supply import show_supply

listings = pd.DataFrame({
    "id": [1, 2, 3],
    "host_id": [10, 11, 12],
    "host_identity_verified": ["verified", "unconfirmed", "unconfirmed"],
    "neighbourhood_group": ["Manhattan", "Manhattan", "Bronx"],
    "room_type": ["Hotel room", "Private room", "Private room"],
    "construction_year": [2010, 2000, 1990],
})
show_supply(listings)
        """).run()
        app.selectbox[1].select("Hotel room").run()

        self.assertFalse(app.exception)
        mix = app.dataframe[0].value.set_index("Borough")
        self.assertEqual(mix.loc["Manhattan", "Share"], 0.5)
        self.assertEqual(mix.loc["Bronx", "Share"], 0)
        self.assertEqual(mix.loc["Bronx", "Listings"], 0)

        app.selectbox[0].select("Bronx").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.info[0].value, "No listings match these filters. Change the borough or room type.")
