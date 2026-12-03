def test_register_user(client, user_data):

    response = client.post(
        "/users/register",
        json=user_data
    )

    assert response.status_code == 201

    data = response.json()

    assert isinstance(data["id"], int)
    assert data["username"] == user_data["username"]

    assert "password" not in data
    assert "hashed_password" not in data



def test_duplicate_username(client, registered_user):
    response = client.post(
        "/users/register",
        json=registered_user
    )

    data = response.json()

    assert response.status_code == 409
    assert data['detail'] == "username already exists"


def test_login_success(client, registered_user):
    response = client.post(
        "/users/token",
        data={
            "username": registered_user["username"],
            "password": registered_user["password"]
        }
    )
    
    assert response.status_code == 200
    assert isinstance(response.json()["access_token"], str)
    assert response.json()["access_token"] != ""


def test_login_wrong_pass(client, registered_user):
    response = client.post(
        "/users/token",
        data={
            "username": registered_user["username"],
            "password": "wrong password"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"