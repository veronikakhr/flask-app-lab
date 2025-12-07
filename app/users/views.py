from flask import request, redirect, url_for, render_template, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from . import users_bp
from app.forms import LoginForm, RegistrationForm
from app.posts.models import User


@users_bp.route("/hi/<string:name>")
def greetings(name):
    name_upper = name.upper() 
    age = request.args.get("age", None)
    return render_template("users/hi.html", name=name_upper, age=age)


@users_bp.route("/admin")
def admin():
    to_url = url_for("users.greetings", name="administrator", age=45, _external=True)
    return redirect(to_url)


@users_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Реєстрація нового користувача"""
    if current_user.is_authenticated:
        return redirect(url_for('users.account'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash(f'Обліковий запис для {form.username.data} успішно створено! Тепер ви можете увійти.', 'success')
        
        login_user(user)
        return redirect(url_for('users.account'))
    
    return render_template('users/register.html', form=form, title='Реєстрація')


@users_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Вхід користувача"""
    if current_user.is_authenticated:
        return redirect(url_for('users.account'))

    form = LoginForm() 
   
    if form.validate_on_submit():
        stmt = db.select(User).where(User.username == form.username.data)
        user = db.session.scalar(stmt)
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            
            remember_message = " (з опцією 'Запам'ятати мене')" if form.remember.data else ""
            flash(f'Ви успішно увійшли як {user.username}{remember_message}!', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('users.account'))
        else:
            flash('Неправильне ім\'я користувача або пароль! Спробуйте ще раз.', 'danger') 

    return render_template('users/login.html', form=form, title='Вхід')


@users_bp.route('/account')
@login_required
def account():
    """Сторінка профілю користувача (доступна тільки авторизованим)"""
    return render_template('users/account.html', user=current_user, title='Профіль')


@users_bp.route('/all_users')
@login_required
def all_users():
    """Список всіх зареєстрованих користувачів (доступно тільки авторизованим)"""
    stmt = db.select(User).order_by(User.id)
    users = db.session.scalars(stmt).all()
    
    return render_template('users/all_users.html', users=users, title='Всі користувачі')


@users_bp.route('/logout')
@login_required
def logout():
    """Вихід користувача"""
    logout_user()
    flash('Ви успішно вийшли з системи.', 'info')
    return redirect(url_for('home'))


@users_bp.route('/profile')
def profile():
    """Старий маршрут profile - перенаправляє на account"""
    if current_user.is_authenticated:
        return redirect(url_for('users.account'))
    else:
        return redirect(url_for('users.login'))