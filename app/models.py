from .extensions import db
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError
from flask_bcrypt import Bcrypt
from sqlalchemy import Boolean
bcrypt = Bcrypt()

class BaseModel(db.Model):
    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True)
    upload_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @classmethod
    def create(cls, **kwargs):
        try:
            instance = cls(**kwargs)
            db.session.add(instance)
            db.session.commit()
            return instance
        except SQLAlchemyError:
            db.session.rollback()
            return None

    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)

    @classmethod
    def get_by_name(cls, name):
        return cls.query.filter_by(name=name).first()

    @classmethod
    def get_all(cls):
        return cls.query.all()

    @classmethod
    def filter_by(cls, **kwargs):
        return cls.query.filter_by(**kwargs).all()

    @classmethod
    def exists(cls, **kwargs):
        return db.session.query(cls.query.filter_by(**kwargs).exists()).scalar()

    def update(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
        try:
            db.session.commit()
            return self
        except SQLAlchemyError:
            db.session.rollback()
            return None

    def delete(self):
        try:
            db.session.delete(self)
            db.session.commit()
            return True
        except SQLAlchemyError:
            db.session.rollback()
            return False

class User(BaseModel):
    __tablename__ = 'users'

    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='user')

    @classmethod
    def create(cls, **kwargs):
        kwargs['password'] = bcrypt.generate_password_hash(kwargs['password']).decode('utf-8')
        return super().create(**kwargs)

    @classmethod
    def get_by_email(cls, email):
        return cls.query.filter_by(email=email).first()

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)

    @classmethod
    def get_users_by_role(cls, role='user'):
        return cls.query.filter_by(role=role).all()

class Company(BaseModel):
    __tablename__ = 'companies'

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(2000), nullable=True)
    logo = db.Column(db.String(100), nullable=True)
    devices = db.relationship('Device', backref='company', lazy='dynamic', cascade="all, delete-orphan")

class Category(BaseModel):
    __tablename__ = 'categories'

    name = db.Column(db.String(100), nullable=False)
    devices = db.relationship('Device', backref='category', lazy='dynamic', cascade="all, delete-orphan")

class Device(BaseModel):
    __tablename__ = 'devices'

    name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    description = db.Column(db.String(2000), nullable=True)
    is_popular = db.Column(Boolean, default=False, nullable=False)  # New boolean attribute
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    images = db.relationship('Image', backref='device', lazy='dynamic', cascade="all, delete-orphan")
    features = db.relationship('Feature', backref='device', lazy='dynamic', cascade="all, delete-orphan")

    # Method to set is_active to True
    def activate(self):
        self.is_popular = True
        db.session.commit()

    # Method to set is_active to False
    def deactivate(self):
        self.is_popular = False
        db.session.commit()

    # Method to toggle is_active value
    def toggle_active(self):
        self.is_popular = not self.is_popular
        db.session.commit()


class Image(BaseModel):
    __tablename__ = 'images'

    filename = db.Column(db.String(100), nullable=False)
    device_id = db.Column(db.Integer, db.ForeignKey('devices.id'), nullable=False)

class Feature(BaseModel):
    __tablename__ = 'features'

    name = db.Column(db.String(100), nullable=False)
    value = db.Column(db.Text, nullable=False)
    device_id = db.Column(db.Integer, db.ForeignKey('devices.id'), nullable=False)

class Subscriber(BaseModel):
    __tablename__ = 'subscribers'

    email = db.Column(db.String(150), nullable=False)

    @classmethod
    def get_by_email(cls, email):
        return cls.query.filter_by(email=email).first()

class View(BaseModel):
    __tablename__ = 'views'

    views_count = db.Column(db.Integer, nullable=False)

class Admin_Code(BaseModel):
    __tablename__ = 'admin_codes'  # Updated table name to reflect the correct purpose

    adminCode = db.Column(db.String(20), nullable=False, default='1234')
    def change_admin_code(self, new_code):
        self.adminCode = new_code
        db.session.commit()  # Save the change to the database

class News(BaseModel):
    __tablename__ = 'news'

    filename = db.Column(db.String(100), nullable=False)

    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)


    @classmethod
    def get_all(cls):
        return cls.query.all()

class Logos(BaseModel):
    __tablename__ = 'logos'

    filename = db.Column(db.String(100), nullable=False)
    link = db.Column(db.String(255), nullable=True)  # Optional link field
    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)


    @classmethod
    def get_all(cls):
        return cls.query.all()