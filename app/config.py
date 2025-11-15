


class Config:
    SECRET_KEY = '12345678'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///users.sqlite3'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max file size

    # Flask-Mail configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = 'motazhassis147123@gmail.com'
    MAIL_PASSWORD = 'yfhz saax zpnj jrbv'
    MAIL_DEFAULT_SENDER = ('Dubai Design', 'motazhassis147123@gmail.com')

