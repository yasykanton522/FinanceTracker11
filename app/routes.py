from flask import render_template, redirect, url_for, flash, request
from app.forms import ChangePasswordForm, RequestResetForm, ResetPasswordForm
from itsdangerous import URLSafeTimedSerializer

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import User, Account, Category
from app.forms import RegisterForm, LoginForm, AccountForm

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

# --- РЕГИСТРАЦИЯ ---
@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Этот email уже занят', 'danger')
            return redirect(url_for('main.register'))
        
        new_user = User(email=form.email.data)
        new_user.set_password(form.password.data)
        db.session.add(new_user)
        db.session.commit()
        
        # Автосоздание базовых категорий
        defaults = [('Еда', 'expense'), ('Транспорт', 'expense'), ('Зарплата', 'income')]
        for name, kind in defaults:
            db.session.add(Category(user_id=new_user.id, name=name, kind=kind))
        db.session.commit()
        
        flash('Регистрация успешна! Теперь войдите.', 'success')
        return redirect(url_for('main.login'))
        
    return render_template('register.html', form=form)

# --- ВХОД ---
@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Неверный email или пароль', 'danger')
            
    return render_template('login.html', form=form)

# --- ВЫХОД ---
@main_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('main.login'))

# --- ЛИЧНЫЙ КАБИНЕТ (Счета) ---
@main_bp.route('/dashboard')
@login_required
def dashboard():
    accounts = Account.query.filter_by(user_id=current_user.id).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', accounts=accounts, categories=categories)

# --- СОЗДАНИЕ СЧЕТА ---
@main_bp.route('/account/create', methods=['GET', 'POST'])
@login_required
def create_account():
    form = AccountForm()
    if form.validate_on_submit():
        new_acc = Account(
            user_id=current_user.id,
            name=form.name.data,
            type=form.type.data,
            initial_balance=form.initial_balance.data
        )
        db.session.add(new_acc)
        db.session.commit()
        flash('Счет успешно создан!', 'success')
        return redirect(url_for('main.dashboard'))
        
    return render_template('create_account.html', form=form)

# --- СМЕНА ПАРОЛЯ ---
@main_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.old_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash('Пароль успешно изменен!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Неверный старый пароль.', 'danger')
    return render_template('change_password.html', form=form)


# --- СБРОС ПАРОЛЯ (Генерация токена) ---
def get_reset_token(user_email, expires_sec=1800):
    s = URLSafeTimedSerializer('SECRET_KEY') # В реальном проекте берем из config
    return s.dumps(user_email, salt='password-reset-salt')

@main_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            token = get_reset_token(user.email)
            # В реальном проекте тут отправка на email. 
            # Для теста мы просто выведем ссылку в терминал!
            reset_url = url_for('main.reset_token', token=token, _external=True)
            print(f"\n=== ССЫЛКА ДЛЯ СБРОСА ПАРОЛЯ ===\n{reset_url}\n=================================\n")
            flash('Ссылка для сброса пароля отправлена в консоль терминала!', 'info')
        else:
            flash('Пользователь с таким email не найден.', 'danger')
    return render_template('reset_request.html', form=form)

@main_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    s = URLSafeTimedSerializer('SECRET_KEY')
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=1800) # Живёт 30 минут
    except:
        flash('Ссылка недействительна или устарела.', 'danger')
        return redirect(url_for('main.reset_request'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=email).first()
        if user:
            user.set_password(form.new_password.data)
            db.session.commit()
            flash('Ваш пароль был обновлен! Теперь вы можете войти.', 'success')
            return redirect(url_for('main.login'))
            
    return render_template('reset_token.html', form=form)