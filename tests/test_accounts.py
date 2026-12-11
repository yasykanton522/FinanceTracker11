from app.models import User, Account

def test_create_account(client, app):
    # Регистрируем и логиним пользователя (пароль минимум 6 символов!)
    client.post('/register', data={
        'email': 'acc@example.com', 
        'password': 'password123', 
        'confirm_password': 'password123'
    })
    client.post('/login', data={
        'email': 'acc@example.com', 
        'password': 'password123'
    })
    
    # Создаем счет
    response = client.post('/account/create', data={
        'name': 'Моя карта',
        'type': 'card',
        'initial_balance': '500.00'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with app.app_context():
        user = User.query.filter_by(email='acc@example.com').first()
        # Проверка на всякий случай, чтобы не было None
        assert user is not None 
        
        account = Account.query.filter_by(user_id=user.id).first()
        assert account is not None
        assert account.name == 'Моя карта'
        assert float(account.initial_balance) == 500.0

def test_dashboard_requires_login(client):
    # Пытаемся зайти на страницу счетов без входа
    response = client.get('/dashboard', follow_redirects=True)
    # Должно перекинуть на страницу входа
    assert b'\xd0\x92\xd1\x85\xd0\xbe\xd0\xb4' in response.data # Слово "Вход" в байтах