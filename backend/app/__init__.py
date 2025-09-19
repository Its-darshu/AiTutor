"""
Multimodal Personal Tutor Backend Application
============================================

Flask application factory for the AI-powered multimodal tutor.
Supports text, voice, and image interactions with personalization.
"""

from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO

from .config.settings import Config
from .routes import auth, tutor, websocket, health
from .middleware.cors_middleware import setup_cors
from .middleware.auth_middleware import setup_auth_middleware
from .middleware.rate_limiter import setup_rate_limiter

socketio = SocketIO(cors_allowed_origins="*")


def create_app(config_class=Config):
    """
    Application factory pattern for Flask app creation.
    
    Args:
        config_class: Configuration class to use
        
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    CORS(app)
    socketio.init_app(app)
    
    # Setup middleware
    setup_cors(app)
    setup_auth_middleware(app)
    setup_rate_limiter(app)
    
    # Register blueprints
    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(tutor.bp, url_prefix='/api/tutor')
    app.register_blueprint(health.bp, url_prefix='/api/health')
    
    # Register WebSocket handlers
    websocket.register_websocket_handlers(socketio)
    
    return app, socketio