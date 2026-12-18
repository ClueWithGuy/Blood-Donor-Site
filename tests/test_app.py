def test_app_config(app):
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite://"

def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200

