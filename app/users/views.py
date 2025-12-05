from flask import render_template, redirect, url_for, flash, request, make_response
from flask_login import login_user, current_user, logout_user, login_required
from app import db
from . import users_bp
from .forms import RegistrationForm, LoginForm
from .models import User




@users_bp.route("/hi/<string:name>")
def greetings(name):
    age = request.args.get("age", "Unknown")
    return render_template("users/hi.html", name=name.upper(), age=age)


@users_bp.route("/admin")
def admin():
    return redirect(url_for('users.greetings', name='Administrator', age=45))




@users_bp.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.resume'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created! You can now login', 'success')
        return redirect(url_for('users.login'))

    return render_template('users/register.html', form=form)


@users_bp.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('users.profile'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('users.profile'))
        else:
            flash('Login failed. Check email and password', 'danger')

    return render_template('users/login.html', form=form)


@users_bp.route("/logout")
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('users.login'))


@users_bp.route("/profile", methods=['GET', 'POST'])
@login_required
def profile():
    cookies = request.cookies.copy()
    if 'session' in cookies:
        del cookies['session']
    all_cookies = cookies.items()

    return render_template('users/profile.html', all_cookies=all_cookies, username=current_user.username)


@users_bp.route("/account")
@login_required
def account():
    return render_template('users/account.html')



@users_bp.route("/cookies", methods=['POST'])
def handle_cookies():
    action = request.form.get('action')
    response = make_response(redirect(url_for('users.profile')))

    if action == 'add':
        key = request.form.get('key')
        value = request.form.get('value')
        response.set_cookie(key, value, max_age=60 * 60 * 24 * 7)
        flash(f'Cookie "{key}" added.', 'success')

    elif action == 'delete_key':
        key = request.form.get('delete_key_name')
        response.delete_cookie(key)
        flash(f'Cookie "{key}" deleted.', 'warning')

    elif action == 'delete_all':
        for key in request.cookies:
            if key != 'session':
                response.delete_cookie(key)
        flash('All cookies deleted.', 'warning')

    return response


@users_bp.route("/theme/<string:theme_name>")
def select_theme(theme_name):
    if theme_name in ['light', 'dark']:
        response = make_response(redirect(url_for('users.profile')))
        response.set_cookie('theme', theme_name, max_age=60 * 60 * 24 * 365)
        flash(f'Theme changed to {theme_name}.', 'info')
        return response

    flash('Invalid theme.', 'danger')
    return redirect(url_for('users.profile'))