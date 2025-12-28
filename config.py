"""
Налаштування платформи турнірів ботів.
"""

import os
from typing import Dict, Any

class Config:
    """Базовий клас конфігурації."""
    
    # Параметри БД
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///tournament.db')
    
    # Налаштування Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Параметри сервера
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Налаштування ігор
    MAX_GAME_TURNS = int(os.getenv('MAX_GAME_TURNS', 100))
    GAME_TIMEOUT = int(os.getenv('GAME_TIMEOUT', 300))  # 5 minutes
    
    # Виконання ботів
    BOT_TIMEOUT = int(os.getenv('BOT_TIMEOUT', 30))  # 30 seconds per bot action
    MAX_BOTS_PER_TOURNAMENT = int(os.getenv('MAX_BOTS_PER_TOURNAMENT', 10))
    
    # Налаштування Docker (для Java-ботів)
    DOCKER_IMAGE_PREFIX = 'ai-bot'
    DOCKER_NETWORK = 'ai-tournament'
    
    # Підтримувані мови
    SUPPORTED_LANGUAGES = ['python', 'java']
    
    # Підтримувані типи ігор
    SUPPORTED_GAME_TYPES = ['simple_game']
    
    # Обмеження на завантаження файлів
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Параметри логування
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/tournament.log')

class DevelopmentConfig(Config):
    """Конфігурація для розробки."""
    DEBUG = True
    FLASK_ENV = 'development'

class ProductionConfig(Config):
    """Конфігурація для продакшену."""
    DEBUG = False
    FLASK_ENV = 'production'
    SECRET_KEY = os.getenv('SECRET_KEY')
    
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable must be set in production")

class TestingConfig(Config):
    """Конфігурація для тестів."""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Відповідність назв режимів → класам
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name: str = None) -> Config:
    """Повертає клас конфігурації за назвою."""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])
