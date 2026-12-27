"""Exercise the API using disposable accounts. Run via python -m tests.test_content."""

import os
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient


def exercise(c):
    def register(name):
        r = c.post(
            "/api/auth/register",
            json=dict(
                name=name, email=name + "@example.com", password="example-password"
            ),
        )
        r.raise_for_status()
        return {"Authorization": "Bearer " + r.json()["token"]}

    auth, other = register("first"), register("second")
    assert c.get("/api/config").json()["prices"] == [999, 1999, 2999, 3999]
    assert c.get("/api/themes/Hospital").status_code == 401
    assert len(c.get("/api/themes/Hospital", headers=auth).json()["palettes"]) == 4
    body = dict(
        company="Example",
        industry="Hospital",
        tagline="Care",
        about="Local",
        phone="+919999999999",
        email="test@example.com",
        address="Hyderabad",
        social=[" "],
        gallery=[""],
    )
    for key, value in [
        ("company", " "),
        ("phone", "abc"),
        ("email", "oops"),
        ("clients", -1),
        ("completed", 1.3),
        ("address", " "),
        ("social", ["invalid"]),
        ("gallery", ["bad url"]),
    ]:
        assert (
            c.post("/api/websites", headers=auth, json={**body, key: value}).status_code
            == 422
        )
    created = c.post("/api/websites", headers=auth, json=body).json()
    assert not created["data"]["social"] and not created["data"]["gallery"]
    site = "/api/websites/" + str(created["id"])
    entry = dict(title="Care", description="Open daily")
    photo = dict(url="https://example.com/first.jpg")
    for key in ("services", "projects", "reviews", "gallery"):
        url = site + "/" + key
        value = photo if key == "gallery" else entry
        changed = (
            dict(url="https://example.com/new.jpg")
            if key == "gallery"
            else dict(entry, title="New")
        )
        assert c.get(url).status_code == 401
        assert c.get(url, headers=auth).json() == []
        assert c.post(url, headers=auth, json={}).status_code == 422
        assert c.post(url, headers=auth, json=value).status_code == 201
        for method, tail, data in [
            ("GET", "", None),
            ("GET", "/0", None),
            ("POST", "", value),
            ("PUT", "/0", changed),
            ("DELETE", "/0", None),
        ]:
            assert (
                c.request(method, url + tail, headers=other, json=data).status_code
                == 404
            )
        assert (
            c.get(url + "/0", headers=auth).json() == c.get(url, headers=auth).json()[0]
        )
        assert c.put(url + "/0", headers=auth, json=changed).is_success
        saved = c.get(site, headers=auth).json()["data"][key][0]
        assert saved == changed["url"] if key == "gallery" else saved["title"] == "New"
        assert c.delete(url + "/0", headers=auth).status_code == 204
        assert c.get(url + "/0", headers=auth).status_code == 404
    assert c.get(site + "/requests", headers=auth).json() == []
    assert (
        c.post(site + "/checkout", headers=auth, json={"tier": True}).status_code == 422
    )
    assert c.post(site + "/checkout", headers=auth, json={"tier": 3}).is_success
    assert c.post(site + "/services", headers=auth, json=entry).is_success
    slug = c.get(site, headers=auth).json()["slug"]
    assert (
        c.get("/api/public/site/" + slug).json()["data"]["services"][0]["title"]
        == "Care"
    )
    assert c.get("/openapi.json").is_success
    print("CRUD, authorization, catalogue, publishing and validation passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(
            FOLIO_TESTING="1",
            JWT_SECRET=os.urandom(32).hex(),
            DATABASE_URL="sqlite:///" + Path(tmp, "check.db").as_posix(),
        )
        import main

        with TestClient(main.app) as client:
            main.initialize_database()
            exercise(client)
