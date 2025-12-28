"""
Flask-додаток для платформи турнірів ботів.
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flasgger import Swagger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.models import Base, Tournament, Bot, Game, GameParticipation
from src.tournament.tournament_manager import TournamentManagerImpl
import os

# Ініціалізуємо Flask із правильними шляхами до шаблонів/статичних файлів
base_dir = os.path.dirname(__file__)
template_dir = os.path.abspath(os.path.join(base_dir, '../../templates'))
static_dir = os.path.abspath(os.path.join(base_dir, '../../static'))
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir, static_url_path='/static')
CORS(app)
app.config['SWAGGER'] = {
    'title': 'AI Tournament Platform API',
    'uiversion': 3,
    'specs_route': '/docs/'
}
swagger_template = {
    'info': {
        'title': 'AI Tournament Platform API',
        'description': 'REST-ендпоінти для керування турнірами, ботами та іграми. '
                       'Документація оновлюється автоматично на основі docstring-ів.',
        'version': '1.0.0',
        'contact': {
            'name': 'Tournament Platform Team',
            'email': 'support@example.com'
        }
    },
    'tags': [
        {'name': 'Tournaments', 'description': 'Операції створення, запуску та перегляду турнірів'},
        {'name': 'Templates', 'description': 'Готові шаблони конфігурацій турнірів'}
    ]
}
swagger = Swagger(app, template=swagger_template)

# Налаштування бази даних
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///tournament.db')
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Фабрика менеджера турнірів (створює сесію на вимогу)
def get_tournament_manager():
    db_session = SessionLocal()
    return TournamentManagerImpl(db_session), db_session

@app.route('/')
def index():
    """Повертає основний веб-інтерфейс."""
    return render_template('index.html')

@app.route('/api/tournaments', methods=['GET'])
def get_tournaments():
    """
    Повертає перелік усіх турнірів.
    ---
    tags:
      - Tournaments
    responses:
      200:
        description: Список існуючих турнірів
        content:
          application/json:
            schema:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: string
                  name:
                    type: string
                  game_type:
                    type: string
                  status:
                    type: string
    """
    try:
        tm, db_session = get_tournament_manager()
        tournaments = db_session.query(Tournament).all()
        
        result = []
        for tournament in tournaments:
            result.append({
                'id': tournament.id,
                'name': tournament.name,
                'game_type': tournament.game_type,
                'status': tournament.status,
                'created_at': tournament.created_at.isoformat() if tournament.created_at else None,
                'bot_count': len(tournament.bots),
                'game_count': len(tournament.games)
            })
        
        db_session.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments', methods=['POST'])
def create_tournament():
    """
    Створює новий турнір.
    ---
    tags:
      - Tournaments
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [name, bots]
            properties:
              name:
                type: string
                example: "Мій турнір"
              game_type:
                type: string
                example: "simple_game"
              bots:
                type: array
                items:
                  type: object
                  required: [name, language, code]
                  properties:
                    name:
                      type: string
                    language:
                      type: string
                      example: "python"
                    code:
                      type: string
    responses:
      200:
        description: Ідентифікатор створеного турніру
        content:
          application/json:
            schema:
              type: object
              properties:
                tournament_id:
                    type: string
      400:
        description: Некоректні дані
      500:
        description: Внутрішня помилка
    """
    try:
        data = request.get_json()
        
        if not data or 'name' not in data or 'bots' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        name = data['name']
        game_type = data.get('game_type', 'simple_game')
        bots = data['bots']
        
        # Переконуємось, що кожен бот має обовʼязкові поля
        for bot in bots:
            if 'name' not in bot or 'language' not in bot or 'code' not in bot:
                return jsonify({'error': 'Each bot must have name, language, and code'}), 400
        
        tm, db_session = get_tournament_manager()
        tournament_id = tm.create_tournament(name, game_type, bots)
        db_session.close()
        
        return jsonify({'tournament_id': tournament_id})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/run', methods=['POST'])
def run_tournament(tournament_id):
    """
    Запускає турнір за вказаним ідентифікатором.
    ---
    tags:
      - Tournaments
    parameters:
      - in: path
        name: tournament_id
        schema:
          type: string
        required: True
    responses:
      200:
        description: Результати запуску
      404:
        description: Турнір не знайдено
      500:
        description: Внутрішня помилка
    """
    try:
        tm, db_session = get_tournament_manager()
        results = tm.run_tournament(tournament_id)
        db_session.close()
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/rerun', methods=['POST'])
def rerun_tournament(tournament_id):
    """Перезапускає турнір, що завершився з помилкою."""
    try:
        tm, db_session = get_tournament_manager()
        
        # Повертаємо турнір у стан created
        tournament = db_session.query(Tournament).filter_by(id=tournament_id).first()
        if not tournament:
            return jsonify({'error': 'Tournament not found'}), 404
        
        # Обнуляємо часові поля та результати
        tournament.status = 'created'
        tournament.started_at = None
        tournament.finished_at = None
        tournament.results = None
        
        # Обнуляємо повʼязані ігри
        games = db_session.query(Game).filter_by(tournament_id=tournament_id).all()
        for game in games:
            game.status = 'pending'
            game.started_at = None
            game.finished_at = None
            game.winner = None
            game.scores = None
            game.replay_data = None
            game.error_message = None
        
        db_session.commit()
        
        # Запускаємо повторно
        results = tm.run_tournament(tournament_id)
        db_session.close()
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/status', methods=['GET'])
def get_tournament_status(tournament_id):
    """
    Повертає статус турніру.
    ---
    tags:
      - Tournaments
    parameters:
      - in: path
        name: tournament_id
        schema:
          type: string
        required: True
    responses:
      200:
        description: Поточний стан турніру
      404:
        description: Турнір не знайдено
    """
    try:
        tm, db_session = get_tournament_manager()
        status = tm.get_tournament_status(tournament_id)
        db_session.close()
        
        return jsonify(status)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/results', methods=['GET'])
def get_tournament_results(tournament_id):
    """
    Повертає результати турніру.
    ---
    tags:
      - Tournaments
    parameters:
      - in: path
        name: tournament_id
        schema:
          type: string
        required: True
    responses:
      200:
        description: Повні результати
      404:
        description: Турнір не знайдено
    """
    try:
        tm, db_session = get_tournament_manager()
        results = tm.get_tournament_results(tournament_id)
        db_session.close()
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/bots', methods=['GET'])
def get_tournament_bots(tournament_id):
    """Повертає список ботів турніру."""
    try:
        tm, db_session = get_tournament_manager()
        bots = db_session.query(Bot).filter_by(tournament_id=tournament_id).all()
        
        result = []
        for bot in bots:
            result.append({
                'id': bot.id,
                'name': bot.name,
                'language': bot.language,
                'author': bot.author,
                'is_valid': bot.is_valid,
                'validation_errors': bot.validation_errors,
                'created_at': bot.created_at.isoformat() if bot.created_at else None
            })
        
        db_session.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/games', methods=['GET'])
def get_tournament_games(tournament_id):
    """Повертає всі зіграні ігри."""
    try:
        tm, db_session = get_tournament_manager()
        games = db_session.query(Game).filter_by(tournament_id=tournament_id).all()
        
        result = []
        for game in games:
            result.append({
                'id': game.id,
                'game_number': game.game_number,
                'status': game.status,
                'started_at': game.started_at.isoformat() if game.started_at else None,
                'finished_at': game.finished_at.isoformat() if game.finished_at else None,
                'winner': game.winner,
                'scores': game.scores,
                'error_message': game.error_message
            })
        
        db_session.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/<tournament_id>/details', methods=['GET'])
def get_tournament_details(tournament_id):
    """Повертає розширену інформацію про турнір."""
    try:
        tm, db_session = get_tournament_manager()
        tournament = db_session.query(Tournament).filter_by(id=tournament_id).first()
        
        if not tournament:
            return jsonify({'error': 'Tournament not found'}), 404
        
        # Зчитуємо ботів
        bots = db_session.query(Bot).filter_by(tournament_id=tournament_id).all()
        bot_list = []
        for bot in bots:
            bot_list.append({
                'id': bot.id,
                'name': bot.name,
                'language': bot.language,
                'author': bot.author,
                'is_valid': bot.is_valid,
                'validation_errors': bot.validation_errors,
                'created_at': bot.created_at.isoformat() if bot.created_at else None
            })
        
        # Зчитуємо ігри
        games = db_session.query(Game).filter_by(tournament_id=tournament_id).all()
        game_list = []
        for game in games:
            game_list.append({
                'id': game.id,
                'game_number': game.game_number,
                'status': game.status,
                'started_at': game.started_at.isoformat() if game.started_at else None,
                'finished_at': game.finished_at.isoformat() if game.finished_at else None,
                'winner': game.winner,
                'scores': game.scores,
                'error_message': game.error_message
            })
        
        # Для кожної гри підтягуємо учасників
        for game in game_list:
            participations = db_session.query(GameParticipation).filter_by(game_id=game['id']).all()
            game['participations'] = []
            for participation in participations:
                bot = db_session.query(Bot).filter_by(id=participation.bot_id).first()
                game['participations'].append({
                    'bot_name': bot.name if bot else f"Bot {participation.bot_id}",
                    'player_id': participation.player_id,
                    'score': participation.score,
                    'actions_taken': participation.actions_taken,
                    'errors_count': participation.errors_count
                })
        
        result = {
            'tournament': {
                'id': tournament.id,
                'name': tournament.name,
                'game_type': tournament.game_type,
                'status': tournament.status,
                'created_at': tournament.created_at.isoformat() if tournament.created_at else None,
                'started_at': tournament.started_at.isoformat() if tournament.started_at else None,
                'finished_at': tournament.finished_at.isoformat() if tournament.finished_at else None,
                'config': tournament.config,
                'results': tournament.results
            },
            'bots': bot_list,
            'games': game_list
        }
        
        db_session.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournament-templates', methods=['GET'])
def get_tournament_templates():
    """Повертає доступні шаблони турнірів."""
    templates = [
        {
            'id': 'basic_python',
            'name': 'Базовий Python-турнір',
            'description': 'Просте змагання двох Python-ботів',
            'game_type': 'simple_game',
            'bot_count': 2,
            'languages': ['python'],
            'difficulty': 'beginner'
        },
        {
            'id': 'aggressive_defensive',
            'name': 'Агресивний проти Захисного',
            'description': 'Стратегічне змагання з різними поведінковими патернами',
            'game_type': 'simple_game',
            'bot_count': 2,
            'languages': ['python'],
            'difficulty': 'intermediate'
        },
        {
            'id': 'four_bot_championship',
            'name': 'Чемпіонат чотирьох ботів',
            'description': 'Турнір із 4 унікальними стратегіями',
            'game_type': 'simple_game',
            'bot_count': 4,
            'languages': ['python'],
            'difficulty': 'intermediate'
        },
        {
            'id': 'python_java',
            'name': 'Python vs Java Championship',
            'description': 'Міжмовне змагання ботів на Python і Java',
            'game_type': 'simple_game',
            'bot_count': 2,
            'languages': ['python', 'java'],
            'difficulty': 'advanced'
        },
        {
            'id': 'stress_test',
            'name': 'Стрес-тест (8 ботів)',
            'description': 'Перевірка продуктивності з 8 простими ботами',
            'game_type': 'simple_game',
            'bot_count': 8,
            'languages': ['python'],
            'difficulty': 'advanced'
        },
        {
            'id': 'fighting_championship',
            'name': 'Арена — бойовий чемпіонат',
            'description': 'Епічний турнір зі зброєю та підсилювачами',
            'game_type': 'fighting_game',
            'bot_count': 3,
            'languages': ['python'],
            'difficulty': 'intermediate'
        },
        {
            'id': 'logic_puzzle',
            'name': 'Чемпіонат логічних пазлів',
            'description': 'Змагання на стратегічне мислення й впізнавання патернів',
            'game_type': 'simple_game',
            'bot_count': 2,
            'languages': ['python'],
            'difficulty': 'intermediate'
        },
        {
            'id': 'team_collect',
            'name': 'Командний збір Очок перемоги',
            'description': '4 боти, дві команди. Перемагає команда з сумарним більшим рахунком.',
            'game_type': 'simple_team_game',
            'bot_count': 4,
            'languages': ['python'],
            'difficulty': 'intermediate'
        }
    ]
    return jsonify(templates)

@app.route('/api/tournament-templates/<template_id>', methods=['GET'])
def get_tournament_template(template_id):
    """Повертає конкретний шаблон турніру разом із кодом ботів."""
    from examples.test_tournaments import TOURNAMENT_EXAMPLES
    
    if template_id in TOURNAMENT_EXAMPLES:
        template_data = TOURNAMENT_EXAMPLES[template_id]
        return jsonify(template_data)
    else:
        return jsonify({'error': 'Template not found'}), 404

@app.route('/api/tournaments/<tournament_id>', methods=['DELETE'])
def delete_tournament(tournament_id):
    """Видаляє конкретний турнір."""
    try:
        tm, db_session = get_tournament_manager()
        result = tm.delete_tournament(tournament_id)
        db_session.close()
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tournaments/clear-all', methods=['DELETE'])
def clear_all_tournaments():
    """Повністю очищає історію турнірів."""
    try:
        tm, db_session = get_tournament_manager()
        result = tm.clear_all_tournaments()
        db_session.close()
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
