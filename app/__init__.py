import os
from flask import Flask
from .config import Config
from .extensions import db, mail
from .routes import main
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    bcrypt = Bcrypt(app)
    db.init_app(app)
    mail.init_app(app)

    migrate = Migrate(app, db)
    
    app.register_blueprint(main)

    return app

