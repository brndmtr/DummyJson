TARGET = "emily.johnson@x.dummyjson.com"

def test_users_contains_target_email(http, base_url):
    r = http.get(f"{base_url}/users")
    assert r.status_code == 200
    users = r.json().get("users", [])
    assert users, "Users list is empty"
    assert any(u.get("email") == TARGET for u in users), f"{TARGET} not found in /users"
