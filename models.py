from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=True)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    first_login = db.Column(db.Boolean, default=True, nullable=False)
    whatsapp_number = db.Column(db.String(20), nullable=True)
    show_whatsapp = db.Column(db.Boolean, default=False, nullable=False)
    vehicles = db.relationship('Vehicle', backref='owner', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        if self.password_hash is None:
            return False
        return check_password_hash(self.password_hash, password)

class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    mileage = db.Column(db.Integer, nullable=False)
    color = db.Column(db.String(50), nullable=False)
    transmission = db.Column(db.String(50), nullable=False) # Manual, Automatico
    fuel_type = db.Column(db.String(50), nullable=False) # Gasolina, Alcool, Flex, Diesel, Eletrico
    steering = db.Column(db.String(50), nullable=False) # Hidraulica, Eletrica, Mecanica
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    images = db.relationship('VehicleImage', backref='vehicle', lazy=True, cascade="all, delete-orphan")

class VehicleImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(256), nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicle.id'), nullable=False)
