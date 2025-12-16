from app.models import Resume

def test_resume_model():
    r = Resume(filename='test.pdf', name='John Doe', email='john@example.com', score=85.5)
    assert r.filename == 'test.pdf'
    assert r.name == 'John Doe'
    assert r.score == 85.5
