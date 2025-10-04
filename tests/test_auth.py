def test_login_and_me(auth_http, base_url):
    r = auth_http.get(f"{base_url}/auth/me")
    assert r.status_code == 200, f"/auth/me failed: {r.status_code} {r.text}"
    me = r.json()
    for k in ("id", "username", "email", "firstName", "lastName"):
        assert me.get(k), f"Missing field {k} in /auth/me"
    assert me["username"].lower() == "emilys"
    assert me["email"].lower() == "emily.johnson@x.dummyjson.com"
