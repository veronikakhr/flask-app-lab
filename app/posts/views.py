from flask import render_template, redirect, url_for, flash, session, request
from app import db
from . import posts_bp
from .models import Post, CategoryEnum, User, Tag
from app.posts.forms import PostForm  


@posts_bp.route('/create', methods=['GET', 'POST'])
def create_post():
    """Створення нового поста"""
    form = PostForm()
    
    stmt = db.select(User).order_by(User.id)
    users = db.session.scalars(stmt).all()
    form.author_id.choices = [(u.id, u.username) for u in users]
    
    stmt = db.select(Tag).order_by(Tag.name)
    tags = db.session.scalars(stmt).all()
    form.tags.choices = [(t.id, t.name) for t in tags]
    
    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.enabled.data,
            posted=form.publish_date.data,
            category=CategoryEnum[form.category.data],
            user_id=form.author_id.data
        )
        
        if form.tags.data:
            selected_tag_ids = form.tags.data
            stmt = db.select(Tag).where(Tag.id.in_(selected_tag_ids))
            selected_tags = db.session.scalars(stmt).all()
            post.tags = list(selected_tags)
        
        db.session.add(post)
        db.session.commit()
        
        flash('Пост успішно створено!', 'success')
        return redirect(url_for('posts.list_posts'))
    
    return render_template('posts/add_post.html', form=form, title='Створити пост')


@posts_bp.route('/', methods=['GET'])
def list_posts():
    """Відображення списку всіх активних постів"""
    stmt = db.select(Post).where(Post.is_active == True).order_by(Post.posted.desc())
    posts = db.session.scalars(stmt).all()
    
    return render_template('posts/posts.html', posts=posts, title='Всі пости')


@posts_bp.route('/<int:id>', methods=['GET'])
def detail_post(id):
    """Перегляд конкретного поста"""
    post = db.session.get(Post, id)
    if not post:
        flash('Пост не знайдено!', 'danger')
        return redirect(url_for('posts.list_posts'))
    
    return render_template('posts/detail_post.html', post=post, title=post.title)


@posts_bp.route('/<int:id>/update', methods=['GET', 'POST'])
def update_post(id):
    """Редагування існуючого поста"""
    post = db.session.get(Post, id)
    if not post:
        flash('Пост не знайдено!', 'danger')
        return redirect(url_for('posts.list_posts'))
    
    form = PostForm(obj=post)
    
    stmt = db.select(User).order_by(User.id)
    users = db.session.scalars(stmt).all()
    form.author_id.choices = [(u.id, u.username) for u in users]
    
    stmt = db.select(Tag).order_by(Tag.name)
    tags = db.session.scalars(stmt).all()
    form.tags.choices = [(t.id, t.name) for t in tags]
    
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.enabled.data
        post.posted = form.publish_date.data
        post.category = CategoryEnum[form.category.data]
        post.user_id = form.author_id.data
        
        if form.tags.data:
            selected_tag_ids = form.tags.data
            stmt = db.select(Tag).where(Tag.id.in_(selected_tag_ids))
            selected_tags = db.session.scalars(stmt).all()
            post.tags = list(selected_tags)
        else:
            post.tags = []
        
        db.session.commit()
        
        flash('Пост успішно оновлено!', 'success')
        return redirect(url_for('posts.detail_post', id=post.id))
    
    form.publish_date.data = post.posted
    form.category.data = post.category.value
    form.enabled.data = post.is_active
    form.author_id.data = post.user_id if post.user_id else (users[0].id if users else None)
    form.tags.data = [tag.id for tag in post.tags]
    
    return render_template('posts/add_post.html', form=form, post=post, title='Редагувати пост')


@posts_bp.route('/<int:id>/delete', methods=['GET', 'POST'])
def delete_post(id):
    """Видалення поста"""
    post = db.session.get(Post, id)
    if not post:
        flash('Пост не знайдено!', 'danger')
        return redirect(url_for('posts.list_posts'))
    
    if request.method == 'POST':
        db.session.delete(post)
        db.session.commit()
        
        flash('Пост успішно видалено!', 'success')
        return redirect(url_for('posts.list_posts'))
    
    return render_template('posts/delete_confirm.html', post=post, title='Видалити пост')