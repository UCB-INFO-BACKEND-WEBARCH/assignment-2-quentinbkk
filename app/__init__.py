from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

# Extensions instantiated outside create_app to avoid circular imports      
db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("SQLALCHEMY_DATABASE_URI", "sqlite:///dev.db")
    

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes.tasks import tasks_bp
    app.register_blueprint(tasks_bp)

    from app.routes.categories import categories_bp
    app.register_blueprint(categories_bp)

    return app

