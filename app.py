from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
app = Flask(__name__)
app.config['SECRET_KEY'] = 'servicebridge-secret-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///service_v2.db'
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# --- Database Models ---

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email_or_phone = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    bookings = db.relationship('Booking', backref='user', lazy=True)

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    image = db.Column(db.String(100), nullable=False)
    price = db.Column(db.String(50), nullable=False)
    bookings = db.relationship('Booking', backref='service', lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    date = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(50), default='Pending')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/services')
def services():
    services = Service.query.all()
    return render_template('services.html', services=services)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email_or_phone = request.form.get('email_or_phone')
        password = request.form.get('password')
        
        user = User.query.filter_by(email_or_phone=email_or_phone).first()
        if user:
            flash('Email or Phone already exists.')
            return redirect(url_for('register'))
            
        new_user = User(email_or_phone=email_or_phone, password=generate_password_hash(password, method='scrypt'))
        db.session.add(new_user)
        db.session.commit()
        
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email_or_phone = request.form.get('email_or_phone')
        password = request.form.get('password')
        
        user = User.query.filter_by(email_or_phone=email_or_phone).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Please check your login details and try again.')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    bookings = Booking.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', bookings=bookings)

@app.route('/booking/<int:service_id>', methods=['GET', 'POST'])
@login_required
def booking(service_id):
    service = Service.query.get_or_404(service_id)
    if request.method == 'POST':
        date = request.form.get('date')
        address = request.form.get('address')
        
        new_booking = Booking(user_id=current_user.id, service_id=service.id, date=date, address=address)
        db.session.add(new_booking)
        db.session.commit()
        
        flash('Booking successful!')
        return redirect(url_for('dashboard'))
    return render_template('booking.html', service=service)

# --- Initialization ---
def init_db():
    with app.app_context():
        db.create_all()
        
        # Populate initial services if empty
        if not Service.query.first():
            services = [
                Service(name='Cleaning', description='Professional home cleaning services', image='cleaning.png', price='₹500/hr'),
                Service(name='Cook', description='Expert cooks for daily meals or events', image='cook.png', price='₹400/hr'),
                Service(name='Electrician', description='Certified electricians for all repairs', image='electrician.png', price='₹600/hr'),
                Service(name='Plumber', description='Reliable plumbing repair and installation', image='plumber.png', price='₹550/hr')
            ]
            db.session.bulk_save_objects(services)
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
