import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import app, activities


class SignupTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.test_activity = {
            "description": "Activity for signup tests",
            "schedule": "Mondays",
            "max_participants": 10,
            "participants": ["student@mergington.edu"],
        }
        self.activities_patch = patch.dict(
            activities, {"Test Activity": self.test_activity}
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)

    def test_rejects_duplicate_signup_without_changing_participants(self):
        response = self.client.post(
            "/activities/Test%20Activity/signup",
            params={"email": "STUDENT@mergington.edu"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            self.test_activity["participants"], ["student@mergington.edu"]
        )

    def test_allows_a_student_to_sign_up_once(self):
        response = self.client.post(
            "/activities/Test%20Activity/signup",
            params={"email": "new.student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.test_activity["participants"],
            ["student@mergington.edu", "new.student@mergington.edu"],
        )

    def test_includes_the_six_new_sample_activities(self):
        response = self.client.get("/activities")

        self.assertEqual(response.status_code, 200)
        for name in (
            "Soccer Team",
            "Volleyball Club",
            "Art Club",
            "Drama Club",
            "Math Club",
            "Debate Club",
        ):
            self.assertIn(name, response.json())

    def test_unregisters_a_participant_case_insensitively(self):
        response = self.client.delete(
            "/activities/Test%20Activity/signup",
            params={"email": "STUDENT@mergington.edu"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.test_activity["participants"], [])

    def test_rejects_unregistering_a_nonparticipant(self):
        response = self.client.delete(
            "/activities/Test%20Activity/signup",
            params={"email": "other.student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            self.test_activity["participants"], ["student@mergington.edu"]
        )


if __name__ == "__main__":
    unittest.main()
