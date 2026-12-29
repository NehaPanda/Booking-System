def test_book_duplicate_list_and_cancel(test_env):
    client = test_env["client"]
    state = test_env["state"]
    event = test_env["event"]

    r1 = client.post(f"/api/v1/events/{event.id}/book")
    assert r1.status_code == 200
    assert r1.json()["remaining_seats"] == 1
    booking_id = r1.json()["booking_id"]

    # Duplicate booking -> 409
    assert client.post(f"/api/v1/events/{event.id}/book").status_code == 409

    # Scoped to current user
    mine = client.get("/api/v1/bookings/me")
    assert mine.status_code == 200
    assert [b["booking_id"] for b in mine.json()] == [booking_id]

    # Other user cannot cancel -> 403
    state["user"] = test_env["other"]
    assert client.post(f"/api/v1/bookings/{booking_id}/cancel").status_code == 403

    # Owner cancels & seat restored; second cancel is idempotent
    state["user"] = test_env["attendee"]
    c1 = client.post(f"/api/v1/bookings/{booking_id}/cancel")
    assert c1.status_code == 200
    assert c1.json()["status"] == "cancelled"
    assert c1.json()["remaining_seats"] == 2

    c2 = client.post(f"/api/v1/bookings/{booking_id}/cancel")
    assert c2.status_code == 200
    assert c2.json()["remaining_seats"] == 2