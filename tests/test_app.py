from urllib.parse import quote

from src.app import activities


def signup_url(activity_name):
    return f"/activities/{quote(activity_name)}/signup"


def unregister_url(activity_name):
    return f"/activities/{quote(activity_name)}/unregister"


def test_root_redirects_to_frontend(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert data == activities
    assert set(data["Chess Club"]) == {
        "description",
        "schedule",
        "max_participants",
        "participants",
    }


def test_responses_disable_stale_cache(client):
    response = client.get("/activities")

    assert response.headers["cache-control"] == "no-cache"


def test_signup_adds_participant(client):
    email = "newstudent@mergington.edu"

    response = client.post(signup_url("Chess Club"), params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert email in activities["Chess Club"]["participants"]


def test_signup_unknown_activity_returns_404(client):
    response = client.post(
        signup_url("Underwater Basket Weaving"),
        params={"email": "newstudent@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_returns_400(client):
    email = activities["Chess Club"]["participants"][0]

    response = client.post(signup_url("Chess Club"), params={"email": email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Chess Club"]["participants"].count(email) == 1


def test_unregister_removes_participant(client):
    email = activities["Chess Club"]["participants"][0]

    response = client.delete(unregister_url("Chess Club"), params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_unknown_activity_returns_404(client):
    response = client.delete(
        unregister_url("Underwater Basket Weaving"),
        params={"email": "michael@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_student_not_signed_up_returns_404(client):
    response = client.delete(
        unregister_url("Chess Club"), params={"email": "nobody@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_signup_then_unregister_round_trip(client):
    email = "roundtrip@mergington.edu"

    assert client.post(signup_url("Soccer Team"), params={"email": email}).status_code == 200
    assert email in client.get("/activities").json()["Soccer Team"]["participants"]

    assert client.delete(unregister_url("Soccer Team"), params={"email": email}).status_code == 200
    assert email not in client.get("/activities").json()["Soccer Team"]["participants"]
