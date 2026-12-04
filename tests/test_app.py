import unittest

from app.app import app, tickets


class CampusHelpTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        tickets.clear()
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "status": "healthy",
            "application": "CampusHelp",
        })

    def test_ticket_submission(self):
        response = self.client.post("/tickets", data={
            "student": "Ada Student",
            "email": "ada@example.edu",
            "title": "Wi-Fi access",
            "description": "Unable to connect in the library.",
        })

        self.assertEqual(response.status_code, 302)
        page = self.client.get("/")
        self.assertIn(b"Wi-Fi access", page.data)
        self.assertIn(b"Ada Student", page.data)

    def test_ticket_submission_rejects_missing_or_oversized_fields(self):
        missing = self.client.post("/tickets", data={
            "student": "Ada Student",
            "email": "ada@example.edu",
            "title": "",
            "description": "Help",
        })
        oversized = self.client.post("/tickets", data={
            "student": "Ada Student",
            "email": "ada@example.edu",
            "title": "x" * 121,
            "description": "Help",
        })
        invalid_email = self.client.post("/tickets", data={
            "student": "Ada Student",
            "email": "not-an-email",
            "title": "Wi-Fi access",
            "description": "Help",
        })

        self.assertEqual(missing.status_code, 400)
        self.assertEqual(oversized.status_code, 400)
        self.assertEqual(invalid_email.status_code, 400)
        self.assertEqual(tickets, [])


if __name__ == "__main__":
    unittest.main()
