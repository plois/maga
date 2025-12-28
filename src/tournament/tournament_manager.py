"""Менеджер турнірів платформи: створення, запуск, історія та очищення даних."""

import time
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
from src.core.interfaces import TournamentManager, GameEngine, BotExecutor
from src.core.models import Tournament, Bot, Game, GameParticipation, Replay
from src.games.simple_game import SimpleGame
from src.games.simple_team_game import SimpleTeamGame
from src.games.fighting_game import FightingGame
from src.executors.python_executor import PythonExecutor
from src.executors.java_executor import JavaExecutor


class TournamentManagerImpl(TournamentManager):
    """Практична реалізація TournamentManager з підтримкою кількох рушіїв та мов."""
    
    def __init__(self, db_session):
        self.db_session = db_session
        self.executors = {
            'python': PythonExecutor(),
            'java': JavaExecutor()
        }
        self.game_engines = {
            'simple_game': SimpleGame,
            'simple_team_game': SimpleTeamGame,
            'fighting_game': FightingGame
        }
        self.active_games = {}
    
    def create_tournament(self, name: str, game_type: str, bot_configs: List[Dict[str, Any]]) -> str:
        """Створює новий запис турніру та всі повʼязані боти."""
        try:
            # Перевіряємо, що тип гри підтримується
            if game_type not in self.game_engines:
                raise ValueError(f"Unsupported game type: {game_type}")
            
            # Створюємо сутність турніру
            tournament = Tournament(
                name=name,
                game_type=game_type,
                status='created',
                config={'bot_count': len(bot_configs)}
            )
            self.db_session.add(tournament)
            self.db_session.flush()  # Потрібен ID для привʼязки ботів
            
            # Додаємо ботів із конфігурації
            for i, bot_config in enumerate(bot_configs):
                bot = Bot(
                    tournament_id=tournament.id,
                    name=bot_config.get('name', f'Bot {i+1}'),
                    language=bot_config.get('language', 'python'),
                    code=bot_config.get('code', ''),
                    author=bot_config.get('author', ''),
                    is_valid=False
                )
                self.db_session.add(bot)
            
            self.db_session.commit()
            
            return str(tournament.id)
            
        except Exception as e:
            self.db_session.rollback()
            raise RuntimeError(f"Failed to create tournament: {str(e)}")
    
    def run_tournament(self, tournament_id: str) -> Dict[str, Any]:
        """Запускає турнір та повертає підсумкові результати."""
        try:
            tournament_id = int(tournament_id)
            tournament = self.db_session.query(Tournament).filter_by(id=tournament_id).first()
            
            if not tournament:
                raise ValueError(f"Tournament {tournament_id} not found")
            
            # Переводимо турнір у стан "running"
            tournament.status = 'running'
            tournament.started_at = datetime.utcnow()
            self.db_session.commit()
            
            # Підтягуємо всіх ботів для цього турніру
            bots = self.db_session.query(Bot).filter_by(tournament_id=tournament_id).all()
            
            # Перевіряємо кожного бота
            valid_bots = []
            for bot in bots:
                if self._validate_bot(bot):
                    valid_bots.append(bot)
                else:
                    bot.is_valid = False
                    self.db_session.commit()
            
            if len(valid_bots) < 2:
                tournament.status = 'error'
                tournament.results = {'error': 'Not enough valid bots to run tournament'}
                self.db_session.commit()
                return {'status': 'error', 'message': 'Not enough valid bots'}
            
            # Запускаємо гру
            results = self._run_tournament_games(tournament, valid_bots)
            
            # Зберігаємо результати
            tournament.status = 'finished'
            tournament.finished_at = datetime.utcnow()
            tournament.results = results
            self.db_session.commit()
            
            return results
            
        except Exception as e:
            self.db_session.rollback()
            raise RuntimeError(f"Failed to run tournament: {str(e)}")
    
    def get_tournament_status(self, tournament_id: str) -> Dict[str, Any]:
        """Повертає поточний стан турніру."""
        try:
            tournament_id = int(tournament_id)
            tournament = self.db_session.query(Tournament).filter_by(id=tournament_id).first()
            
            if not tournament:
                return {'error': 'Tournament not found'}
            
            return {
                'id': tournament.id,
                'name': tournament.name,
                'game_type': tournament.game_type,
                'status': tournament.status,
                'created_at': tournament.created_at.isoformat() if tournament.created_at else None,
                'started_at': tournament.started_at.isoformat() if tournament.started_at else None,
                'finished_at': tournament.finished_at.isoformat() if tournament.finished_at else None,
                'bot_count': len(tournament.bots),
                'game_count': len(tournament.games)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_tournament_results(self, tournament_id: str) -> Dict[str, Any]:
        """Повертає збережені результати завершеного турніру."""
        try:
            tournament_id = int(tournament_id)
            tournament = self.db_session.query(Tournament).filter_by(id=tournament_id).first()
            
            if not tournament:
                return {'error': 'Tournament not found'}
            
            if tournament.status != 'finished':
                return {'error': 'Tournament not finished yet'}
            
            return tournament.results or {}
            
        except Exception as e:
            return {'error': str(e)}
    
    def delete_tournament(self, tournament_id: str) -> Dict[str, Any]:
        """Видаляє турнір разом із повʼязаними іграми та ботами."""
        try:
            tournament_id = int(tournament_id)
            tournament = self.db_session.query(Tournament).filter_by(id=tournament_id).first()
            
            if not tournament:
                return {'error': 'Tournament not found'}
            
            # Видаляємо всі залежні дані
            # Спершу участі в іграх (через зовнішні ключі)
            for game in tournament.games:
                for participation in game.participations:
                    self.db_session.delete(participation)
            
            # Потім ігри
            for game in tournament.games:
                self.db_session.delete(game)
            
            # Далі ботів
            for bot in tournament.bots:
                self.db_session.delete(bot)
            
            # І нарешті сам турнір
            self.db_session.delete(tournament)
            self.db_session.commit()
            
            return {'success': True, 'message': f'Tournament {tournament_id} deleted successfully'}
            
        except Exception as e:
            self.db_session.rollback()
            return {'error': str(e)}
    
    def clear_all_tournaments(self) -> Dict[str, Any]:
        """Повністю очищає історію турнірів."""
        try:
            # Видаляємо участі у всіх іграх
            self.db_session.query(GameParticipation).delete()
            
            # Видаляємо ігри
            self.db_session.query(Game).delete()
            
            # Видаляємо ботів
            self.db_session.query(Bot).delete()
            
            # Підраховуємо та видаляємо турніри
            deleted_count = self.db_session.query(Tournament).count()
            self.db_session.query(Tournament).delete()
            
            # Видаляємо реплеї
            self.db_session.query(Replay).delete()
            
            self.db_session.commit()
            
            return {
                'success': True, 
                'message': f'All tournament history cleared successfully. Deleted {deleted_count} tournaments.'
            }
            
        except Exception as e:
            self.db_session.rollback()
            return {'error': str(e)}
    
    def _validate_bot(self, bot: Bot) -> bool:
        """Перевіряє код бота та зберігає результат."""
        try:
            language = bot.language.lower()
            if language not in self.executors:
                bot.validation_errors = f"Unsupported language: {language}"
                return False
            
            executor = self.executors[language]
            is_valid = executor.validate_code(bot.code)
            
            if not is_valid:
                bot.validation_errors = "Code validation failed"
                return False
            
            bot.is_valid = True
            bot.validation_errors = None
            return True
            
        except Exception as e:
            bot.validation_errors = str(e)
            return False
    
    def _run_tournament_games(self, tournament: Tournament, bots: List[Bot]) -> Dict[str, Any]:
        """Запускає всі ігри турніру (поки що одну)."""
        game_type = tournament.game_type
        game_engine_class = self.game_engines[game_type]
        
        # Поки що проводимо один матч за участю всіх ботів
        # У майбутньому можна буде додати сітки/раунди
        game = Game(
            tournament_id=tournament.id,
            game_number=1,
            status='running',
            started_at=datetime.utcnow()
        )
        self.db_session.add(game)
        self.db_session.flush()
        
        # Фіксуємо участі ботів у грі
        for i, bot in enumerate(bots):
            participation = GameParticipation(
                game_id=game.id,
                bot_id=bot.id,
                player_id=f"player_{i}"
            )
            self.db_session.add(participation)
        
        self.db_session.commit()
        
        try:
            # Запускаємо матч
            game_result = self._run_single_game(game, bots, game_engine_class)
            
            # Зберігаємо результати та реплей
            game.status = 'finished'
            game.finished_at = datetime.utcnow()
            game.winner = game_result.winner
            game.scores = game_result.scores
            game.replay_data = game_result.replay_data
            
            # Проставляємо очки для кожного участника
            for participation in game.participations:
                bot_id = f"bot_{participation.bot_id}"
                if bot_id in game_result.scores:
                    participation.score = game_result.scores[bot_id]
            
            self.db_session.commit()
            
            return {
                'winner': game_result.winner,
                'scores': game_result.scores,
                'game_duration': game_result.game_duration,
                'total_turns': game_result.total_turns,
                'replay_data': game_result.replay_data,
                'metadata': game_result.metadata,
                'replay_available': True
            }
            
        except Exception as e:
            game.status = 'error'
            game.error_message = str(e)
            self.db_session.commit()
            raise
    
    def _run_single_game(self, game: Game, bots: List[Bot], game_engine_class) -> Any:
        """Проводить окрему гру з переданими ботами."""
        # Створюємо екземпляр рушія
        game_engine = game_engine_class()
        
        # Визначаємо тип гри турніру
        tournament = self.db_session.query(Tournament).filter_by(id=game.tournament_id).first()
        game_type = tournament.game_type if tournament else 'simple_game'
        
        # Готуємо конфіг та порядок ботів
        bot_configs = []
        bot_instances = {}
        
        for i, bot in enumerate(bots):
            bot_id = f"bot_{i}"
            bot_config = {
                'bot_id': bot_id,
                'name': bot.name,
                'language': bot.language,
                'code': bot.code
            }
            bot_configs.append(bot_config)
        
        # Запускаємо гру в рушії
        game_id = game_engine.initialize_game(bot_configs)
        
        # Створюємо інстанси ботів
        for i, bot in enumerate(bots):
            bot_id = f"bot_{i}"
            language = bot.language.lower()
            executor = self.executors[language]
            
            try:
                bot_instance = executor.create_bot_instance(bot.code, bot_id)
                bot_instance.initialize(bot_id, {'game_type': game_type})
                bot_instances[bot_id] = bot_instance
            except Exception as e:
                print(f"Failed to create bot instance for {bot.name}: {e}")
                # Для Java піднімаємо мок, якщо Docker недоступний
                if language == 'java':
                    print(f"Creating mock Java bot for {bot.name} (Docker not available)")
                    from src.executors.java_executor import MockJavaBot
                    mock_bot = MockJavaBot(bot_id)
                    mock_bot.initialize(bot_id, {'game_type': game_type})
                    bot_instances[bot_id] = mock_bot
                else:
                    continue
        
        # Основний цикл гри
        while not game_engine.is_game_finished():
            # Знімаємо спостереження та дії для кожного бота
            for bot_id, bot_instance in bot_instances.items():
                try:
                    observation = game_engine.get_observation(bot_id)
                    
                    # Вимірюємо час відповіді бота
                    import time
                    start_time = time.time()
                    action = bot_instance.get_action(observation)
                    execution_time = time.time() - start_time
                    
                    # Передаємо дію разом з часом виконання
                    game_engine.apply_action(action, execution_time)
                except Exception as e:
                    print(f"Error with bot {bot_id}: {e}")
                    # Все одно фіксуємо помилку як окрему дію
                    try:
                        # Створюємо службову дію з описом помилки
                        from src.core.interfaces import BotAction
                        error_action = BotAction(
                            action_type='error',
                            parameters={'error': str(e)},
                            bot_id=bot_id,
                            turn_number=game_engine.turn_number,
                            timestamp=time.time()
                        )
                        game_engine.apply_action(error_action, 0.0)
                    except:
                        pass
                    continue
            
            # Переходимо до наступного ходу
            game_engine.advance_turn()
        
        # Прибираємо інстанси ботів
        for bot_instance in bot_instances.values():
            try:
                bot_instance.cleanup()
            except Exception:
                pass
        
        # Повертаємо фінальний результат
        return game_engine.get_game_result()
