import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_activity(monkeypatch):
    activity = {
        "description": "Activity for signup tests",
        "schedule": "Mondays",
        "max_participants": 10,
        "participants": ["student@mergington.edu"],
    }
    monkeypatch.setitem(activities, "Test Activity", activity)
    return activity


def test_get_activities_includes_sample_activities(client, test_activity):
    # Arrange
    expected_names = {
        "Soccer Team",
        "Volleyball Club",
        "Art Club",
        "Drama Club",
        "Math Club",
        "Debate Club",
        "Test Activity",
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert expected_names.issubset(response.json())
    assert response.json()["Test Activity"]["participants"] == [
        "student@mergington.edu"
    ]


def test_allows_a_student_to_sign_up_once(client, test_activity):
    # Arrange
    email = "new.student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert test_activity["participants"] == [
        "student@mergington.edu",
        email,
    ]


def test_rejects_duplicate_signup_case_insensitively(client, test_activity):
    # Arrange
    duplicate_email = "STUDENT@mergington.edu"

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": duplicate_email},
    )

    # Assert
    assert response.status_code == 400
    assert test_activity["participants"] == ["student@mergington.edu"]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregisters_a_participant_case_insensitively(client, test_activity):
    # Arrange
    email = "STUDENT@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert test_activity["participants"] == []


def test_unregister_rejects_a_nonparticipant(client, test_activity):
    # Arrange
    email = "other.student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert (
        response.json()["detail"]
        == "Student is not signed up for this activity"
    )
    assert test_activity["participants"] == ["student@mergington.edu"]


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
