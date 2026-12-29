def test_list_and_get_event(test_env):
    client = test_env["client"]
    event = test_env["event"]

    all_res = client.get("/api/v1/events/")
    assert all_res.status_code == 200
    assert any(e["id"] == event.id for e in all_res.json())

    one_res = client.get(f"/api/v1/events/{event.id}")
    assert one_res.status_code == 200
    assert one_res.json()["title"] == "FastAPI Meetup"


def test_create_event_rbac_and_delete_ownership(test_env):
    client = test_env["client"]
    state = test_env["state"]
    event = test_env["event"]

    # Attendee cannot create an event -> 403
    denied = client.post(
        "/api/v1/events/",
        json={
            "title": "Blocked Event",
            "venue": "Hyderabad Tech Hub",
            "total_seats": 10,
        },
    )
    assert denied.status_code == 403

    # Organizer can create -> 201
    state["user"] = test_env["organizer"]
    created = client.post(
        "/api/v1/events/",
        json={
            "title": "GenAI Workshop",
            "venue": "Hyderabad Tech Hub",
            "total_seats": 5,
        },
    )
    assert created.status_code == 201, created.json()
    created_id = created.json()["id"]

    # Organizer can delete own event -> 204
    deleted = client.delete(f"/api/v1/events/{created_id}")
    assert deleted.status_code == 204

    # Attendee cannot delete existing event -> 403
    state["user"] = test_env["attendee"]
    del_denied = client.delete(f"/api/v1/events/{event.id}")
    assert del_denied.status_code == 403


def test_sold_out_returns_409(test_env):
    client = test_env["client"]
    state = test_env["state"]
    event = test_env["event"]

    # Seat 1: attendee
    assert client.post(f"/api/v1/events/{event.id}/book").status_code == 200

    # Seat 2: other
    state["user"] = test_env["other"]
    assert client.post(f"/api/v1/events/{event.id}/book").status_code == 200

    # Seat 3: sold out -> 409
    state["user"] = test_env["organizer"]
    sold_out = client.post(f"/api/v1/events/{event.id}/book")
    assert sold_out.status_code == 409