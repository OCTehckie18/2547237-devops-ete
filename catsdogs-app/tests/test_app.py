from app import app, votes


def test_health():
    r = app.test_client().get("/healthz")
    assert r.status_code == 200 and r.get_json() == {"status": "ok"}


def test_vote_cats_increments():
    before = votes["cats"]
    r = app.test_client().post("/vote", json={"choice": "cats"})
    assert r.status_code == 200 and votes["cats"] == before + 1


def test_invalid_vote_rejected():
    assert app.test_client().post("/vote", json={"choice": "birds"}).status_code == 400
