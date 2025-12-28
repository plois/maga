#!/usr/bin/env python3
"""
Головна точка входу платформи турнірів ботів.
Запускає веб-інтерфейс для створення та проведення змагань між ботами.
"""

import os
import sys
from flask import Flask
from src.api.app import app

def main():
    """Основна точка входу застосунку."""
    print("Платформа турнірів ботів")
    print("=" * 40)
    print("Запускаємо платформу турнірів...")
    
    # Налаштовуємо дефолтні змінні середовища
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ.setdefault('DATABASE_URL', 'sqlite:///tournament.db')
    
    # Запускаємо Flask-додаток
    app.run(
        host='0.0.0.0',
        port=5253,
        debug=True
    )

if __name__ == '__main__':
    main()
