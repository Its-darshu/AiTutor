"""
Main entry point for the Multimodal Personal Tutor Flask application.
"""

import os
from app import create_app, socketio
from config.settings import Config, DevelopmentConfig, ProductionConfig

# Determine configuration based on environment
config_class = DevelopmentConfig if os.getenv('FLASK_ENV') == 'development' else ProductionConfig

# Create Flask application
app, socketio = create_app(config_class)

if __name__ == '__main__':
    # Run the application with WebSocket support
    socketio.run(
        app, 
        debug=config_class.DEBUG,
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000))
    )