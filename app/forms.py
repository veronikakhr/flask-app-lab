from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp, Optional, EqualTo, ValidationError
from flask_login import current_user
from app import db
from app.posts.models import User


class ContactForm(FlaskForm):
    name = StringField('Ім\'я', 
                       validators=[DataRequired(message="Це поле обов'язкове."), 
                                   Length(min=4, max=10, message="Ім'я повинно бути від 4 до 10 символів.")])
    
    email = StringField('Email', 
                        validators=[DataRequired(message="Це поле обов'язкове."), 
                                    Email(message="Введіть коректний email.")])
    
    phone = StringField('Телефон', 
                        validators=[Optional(), 
                                    Regexp(r'^\+380\d{9}$', 
                                           message="Формат телефону має бути +380XXXXXXXXX.")])
    
    subject = SelectField('Тема', 
                          validators=[DataRequired(message="Будь ласка, оберіть тему.")],
                          choices=[
                              ('', 'Оберіть тему...'),
                              ('general', 'Загальне питання'),
                              ('support', 'Технічна підтримка'),
                              ('feedback', 'Відгук')
                          ])
    
    message = TextAreaField('Повідомлення', 
                            validators=[DataRequired(message="Це поле обов'язкове."), 
                                        Length(max=500, message="Повідомлення не повинно перевищувати 500 символів.")],
                            render_kw={'rows': 5}
                            )
    
    submit = SubmitField('Відправити')


class LoginForm(FlaskForm):
    username = StringField('Ім\'я користувача', 
                           validators=[DataRequired(message="Це поле обов'язкове.")])
    
    password = PasswordField('Пароль', 
                             validators=[DataRequired(message="Це поле обов'язкове.")])
    
    remember = BooleanField('Запам\'ятати мене')
    
    submit = SubmitField('Увійти')


class RegistrationForm(FlaskForm):
    """Форма реєстрації нового користувача"""
    
    username = StringField('Ім\'я користувача',
                           validators=[
                               DataRequired(message="Це поле обов'язкове."),
                               Length(min=3, max=20, message="Ім'я користувача має бути від 3 до 20 символів.")
                           ])
    
    email = StringField('Email',
                        validators=[
                            DataRequired(message="Це поле обов'язкове."),
                            Email(message="Введіть коректний email.")
                        ])
    
    password = PasswordField('Пароль',
                             validators=[
                                 DataRequired(message="Це поле обов'язкове."),
                                 Length(min=6, message="Пароль має бути мінімум 6 символів.")
                             ])
    
    confirm_password = PasswordField('Підтвердіть пароль',
                                     validators=[
                                         DataRequired(message="Це поле обов'язкове."),
                                         EqualTo('password', message='Паролі повинні співпадати.')
                                     ])
    
    submit = SubmitField('Зареєструватися')
    
    def validate_username(self, username):
        """Перевірка унікальності username"""
        stmt = db.select(User).where(User.username == username.data)
        user = db.session.scalar(stmt)
        if user:
            raise ValidationError('Це ім\'я користувача вже зайняте. Виберіть інше.')
    
    def validate_email(self, email):
        """Перевірка унікальності email"""
        stmt = db.select(User).where(User.email == email.data)
        user = db.session.scalar(stmt)
        if user:
            raise ValidationError('Ця електронна адреса вже зареєстрована. Використайте іншу.')


class UpdateAccountForm(FlaskForm):
    """Форма оновлення профілю користувача"""
    
    username = StringField('Ім\'я користувача',
                           validators=[
                               DataRequired(message="Це поле обов'язкове."),
                               Length(min=3, max=20, message="Ім'я користувача має бути від 3 до 20 символів.")
                           ])
    
    email = StringField('Email',
                        validators=[
                            DataRequired(message="Це поле обов'язкове."),
                            Email(message="Введіть коректний email.")
                        ])
    
    about_me = TextAreaField('Про мене',
                             validators=[
                                 Length(max=500, message="Опис не повинен перевищувати 500 символів.")
                             ],
                             render_kw={'rows': 4}
                             )
    
    picture = FileField('Оновити фото профілю', 
                        validators=[FileAllowed(['jpg', 'png', 'jpeg'], 'Тільки зображення!')])
    
    submit = SubmitField('Оновити')
    
    def validate_username(self, username):
        """Перевірка унікальності username (якщо змінюється)"""
        if username.data != current_user.username:
            stmt = db.select(User).where(User.username == username.data)
            user = db.session.scalar(stmt)
            if user:
                raise ValidationError('Це ім\'я користувача вже зайняте. Виберіть інше.')
    
    def validate_email(self, email):
        """Перевірка унікальності email (якщо змінюється)"""
        if email.data != current_user.email:
            stmt = db.select(User).where(User.email == email.data)
            user = db.session.scalar(stmt)
            if user:
                raise ValidationError('Ця електронна адреса вже зареєстрована. Використайте іншу.')


class ChangePasswordForm(FlaskForm):
    """Форма зміни пароля"""
    
    old_password = PasswordField('Поточний пароль',
                                 validators=[
                                     DataRequired(message="Це поле обов'язкове.")
                                 ])
    
    new_password = PasswordField('Новий пароль',
                                 validators=[
                                     DataRequired(message="Це поле обов'язкове."),
                                     Length(min=6, message="Пароль має бути мінімум 6 символів.")
                                 ])
    
    confirm_new_password = PasswordField('Підтвердіть новий пароль',
                                         validators=[
                                             DataRequired(message="Це поле обов'язкове."),
                                             EqualTo('new_password', message='Паролі повинні співпадати.')
                                         ])
    
    submit = SubmitField('Змінити пароль')