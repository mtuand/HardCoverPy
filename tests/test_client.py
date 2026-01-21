from unittest.mock import patch
from hardcover.client import HardCoverClient
from hardcover.models.users import UserModel

def test_hardcoverclient_get_me():
    # Fake API response for 'me'
    fake_me_response = {
        "me": [
            {"id": 123}  # Minimal fields required by get_me()
        ]
    }

    # Patch TransportLayer.execute **before** creating the client
    with patch("hardcover.client.TransportLayer.execute", return_value=fake_me_response):
        client = HardCoverClient()  # __init__ calls get_me() internally

        # Assert user_id is set correctly
        assert client.user_id == 123
        assert isinstance(client.user_id, int)

        # Optionally test get_me() separately
        user = client.get_me()
        assert isinstance(user, UserModel)
        assert user.id == 123