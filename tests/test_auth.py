from app.models import User, Category

def test_register_user_and_create_categories(client, app):
    # Отправляем POST-запрос на регистрацию
    response = client.post('/register', data={
        'email': 'test@example.com',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    # Проверяем, что пользователь создался
    with app.app_context():
        user = User.query.filter_by(email='test@example.com').first()
        assert user is not None
        
        # Проверяем, что категории создались автоматически
        categories = Category.query.filter_by(user_id=user.id).all()
        assert len(categories) == 3
        assert any(c.name == 'Еда' for c in categories)