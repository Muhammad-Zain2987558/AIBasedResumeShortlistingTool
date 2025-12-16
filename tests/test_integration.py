def test_upload_redirect(client):
    response = client.get('/upload')
    assert response.status_code == 200
