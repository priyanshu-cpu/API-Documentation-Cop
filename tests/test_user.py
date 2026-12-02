def test_register_user(client, user_data):

    response = client.post(
        "/users/register",
        json=user_data
    )

    assert response.status_code == 201


def test_duplicate_username(client, registered_user, user_data):
    response = client.post(
        "/users/register",
        json=user_data
    )

    data = response.json()

    assert data['detail'] == "username already exists"