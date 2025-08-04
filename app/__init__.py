from flask import Flask
from app.config import Config

def create_app(config_class=Config):
    """
    Factory function para criar a aplicação Flask
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Registra os blueprints
    from app.controllers.main_controller import main_bp
    from app.controllers.download_controller import download_bp
    from app.controllers.queue_controller import queue_bp
    from app.controllers.playlist_controller import playlist_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(download_bp, url_prefix='/api/v1')
    app.register_blueprint(queue_bp, url_prefix='/api/v1/queue')
    app.register_blueprint(playlist_bp, url_prefix='/api/v1')
    
    return app 