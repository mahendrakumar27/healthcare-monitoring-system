import os
import sqlite3
import tempfile
import unittest

import app as portal


class AdminDashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        portal.DB = os.path.join(self.temp_dir.name, "test-healthcare.db")
        portal.init_db()
        self.client = portal.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def sign_in(self):
        return self.client.post(
            "/login",
            data={"username": portal.ADMIN_USERNAME, "password": portal.ADMIN_PASSWORD},
            follow_redirects=True,
        )

    def test_public_directory_and_facility_detail_still_render(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Government facilities", home.data)

        with sqlite3.connect(portal.DB) as connection:
            facility_id = connection.execute(
                "SELECT id FROM facilities ORDER BY id LIMIT 1"
            ).fetchone()[0]

        detail = self.client.get(f"/facility/{facility_id}")
        self.assertEqual(detail.status_code, 200)
        self.assertIn(b"DEMO / SAMPLE DATA", detail.data)

    def test_dashboard_and_named_medicine_inventory_render(self):
        dashboard = self.sign_in()
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn(b"Admin dashboard", dashboard.data)
        self.assertIn(b"Bed availability alerts", dashboard.data)

        inventory = self.client.get("/officials/medicines")
        self.assertEqual(inventory.status_code, 200)
        self.assertIn(b"Medicine inventory", inventory.data)
        self.assertIn(b"Paracetamol tablets (demo)", inventory.data)

    def test_medicine_entry_can_be_added_and_updated(self):
        self.sign_in()
        with sqlite3.connect(portal.DB) as connection:
            facility_id = connection.execute(
                "SELECT id FROM facilities ORDER BY id LIMIT 1"
            ).fetchone()[0]

        response = self.client.post(
            "/officials/medicines",
            data={
                "facility_id": str(facility_id),
                "medicine_name": "Test medicine (demo)",
                "quantity": "12",
                "low_stock_threshold": "4",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        with sqlite3.connect(portal.DB) as connection:
            medicine_id = connection.execute(
                "SELECT id FROM medicines WHERE medicine_name=?",
                ("Test medicine (demo)",),
            ).fetchone()[0]

        updated = self.client.post(
            f"/officials/medicines/update/{medicine_id}",
            data={"quantity": "2", "low_stock_threshold": "5"},
            follow_redirects=True,
        )
        self.assertEqual(updated.status_code, 200)

        with sqlite3.connect(portal.DB) as connection:
            quantity, threshold = connection.execute(
                "SELECT quantity,low_stock_threshold FROM medicines WHERE id=?",
                (medicine_id,),
            ).fetchone()
        self.assertEqual((quantity, threshold), (2, 5))

    def test_bed_threshold_can_be_changed(self):
        self.sign_in()
        response = self.client.post(
            "/officials/settings",
            data={"bed_threshold": "7"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(portal.get_bed_threshold(), 7)

    def test_invalid_bed_counts_are_rejected(self):
        self.sign_in()
        with sqlite3.connect(portal.DB) as connection:
            before = connection.execute("SELECT COUNT(*) FROM facilities").fetchone()[0]

        response = self.client.post(
            "/officials/add",
            data={
                "name": "Invalid sample facility",
                "facility_type": "PHC",
                "taluka": "Satara",
                "total_beds": "2",
                "available_beds": "3",
                "medicine_stock": "5",
                "medicine_threshold": "2",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please enter valid details", response.data)
        with sqlite3.connect(portal.DB) as connection:
            after = connection.execute("SELECT COUNT(*) FROM facilities").fetchone()[0]
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
