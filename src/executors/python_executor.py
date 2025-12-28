"""
Реалізація виконавця Python-ботів з обовʼязковою ізоляцією у Docker-контейнерах.
"""

import ast
import json
import os
import shutil
import tempfile
from typing import Any, Dict, Optional

try:
    import docker
    from docker.errors import ContainerError
except ImportError:  # pragma: no cover - Docker може бути відсутнім на CI
    docker = None  # type: ignore
    ContainerError = Exception  # type: ignore

from src.core.interfaces import BotInterface, BotExecutor, GameObservation, BotAction
from src.executors.container_sandbox import ContainerSandbox


class PythonContainerBot(BotInterface):
    """
    Запускає користувацький Python-бот у виділеному контейнері та виконує всі команди
    через міст `bridge.py`, що відповідає за серіалізацію стану між ходами.
    """

    BRIDGE_SCRIPT = r"""
import importlib.util
import json
import os
import pickle
import sys
import traceback

CODE_PATH = "/bot/bot_code.py"
STATE_PATH = "/bot/bot_state.pkl"
ORIGINAL_STDOUT = sys.stdout
sys.stdout = sys.stderr


def load_module():
    spec = importlib.util.spec_from_file_location("bot_module", CODE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["bot_module"] = module
    spec.loader.exec_module(module)
    return module


def resolve_bot_class(module):
    for attr in dir(module):
        obj = getattr(module, attr)
        if isinstance(obj, type) and hasattr(obj, "get_action"):
            return obj
    raise RuntimeError("Не знайдено класу з методом get_action")


def load_bot_instance(bot_cls):
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "rb") as fh:
            return pickle.load(fh)
    return bot_cls()


def save_bot_instance(bot):
    with open(STATE_PATH, "wb") as fh:
        pickle.dump(bot, fh)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("command is required")
    command = sys.argv[1]
    payload = json.loads(os.environ.get("BOT_PAYLOAD", "{}"))

    module = load_module()
    bot_cls = resolve_bot_class(module)
    bot = load_bot_instance(bot_cls)

    response = {}
    if command == "init":
        cfg = payload.get("game_config", {})
        bot_id = payload.get("bot_id")
        if hasattr(bot, "initialize"):
            bot.initialize(bot_id, cfg)
        response = {"status": "ok"}
    elif command == "action":
        observation = payload.get("observation", {})
        action = bot.get_action(observation)
        response = {"action": action}
    elif command == "cleanup":
        if hasattr(bot, "cleanup"):
            bot.cleanup()
        if os.path.exists(STATE_PATH):
            os.remove(STATE_PATH)
        response = {"status": "ok"}
    else:
        raise RuntimeError(f"Unsupported command {command}")

    if command != "cleanup":
        save_bot_instance(bot)

    print(json.dumps(response), file=ORIGINAL_STDOUT, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
"""

    def __init__(self, bot_id: str, code: str, docker_client, image: str = "python:3.10-slim"):
        self.bot_id = bot_id
        self.docker_client = docker_client
        self.image = image
        self.workdir = tempfile.mkdtemp(prefix=f"pybot_{bot_id}_")
        self._write_file("bot_code.py", code)
        self._write_file("bridge.py", self.BRIDGE_SCRIPT.strip() + "\n")
        self.sandbox = ContainerSandbox(
            docker_client=self.docker_client,
            language="python",
            bot_id=bot_id,
            image=self.image,
            host_workdir=self.workdir,
            container_workdir="/bot",
            volumes={self.workdir: {"bind": "/bot", "mode": "rw"}},
            network_disabled=True,
        )

    def _write_file(self, filename: str, content: str) -> None:
        path = os.path.join(self.workdir, filename)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)

    def _run_bridge(
        self,
        command: str,
        payload: Optional[Dict[str, Any]] = None,
        expect_response: bool = True,
    ) -> Dict[str, Any]:
        env = {}
        if payload is not None:
            env["BOT_PAYLOAD"] = json.dumps(payload)
        try:
            decoded = (
                self.sandbox.exec(
                    ["python3", "/bot/bridge.py", command],
                    environment=env,
                )
                .decode()
                .strip()
            )
            if not expect_response:
                return {}
            if not decoded:
                raise RuntimeError("Python container returned empty response.")
            try:
                return json.loads(decoded)
            except json.JSONDecodeError as exc:
                snippet = decoded[:200]
                raise RuntimeError(
                    f"Invalid JSON від python-контейнера ({command}): {snippet}"
                ) from exc
        except ContainerError as exc:
            stderr = ""
            if hasattr(exc, "stderr") and exc.stderr:
                stderr = exc.stderr.decode(errors="ignore").strip()
            raise RuntimeError(f"Python container error ({command}): {stderr}") from exc
        except RuntimeError as exc:
            raise RuntimeError(f"Python container command failed ({command}): {exc}") from exc

    def initialize(self, bot_id: str, game_config: Dict[str, Any]) -> None:
        self._run_bridge("init", {"bot_id": bot_id, "game_config": game_config or {}}, expect_response=False)

    def get_action(self, observation: GameObservation) -> BotAction:
        obs_dict = observation.game_state.copy()
        obs_dict.update(
            {
                "turn_number": observation.turn_number,
                "player_id": observation.player_id,
                "available_actions": observation.available_actions,
                "metadata": observation.metadata or {},
            }
        )
        response = self._run_bridge("action", {"observation": obs_dict})
        action_data = response.get("action")
        if isinstance(action_data, dict):
            action_type = action_data.get("action_type", "unknown")
            parameters = action_data.get("parameters", {})
        else:
            action_type = str(action_data)
            parameters = {}
        return BotAction(
            action_type=action_type,
            parameters=parameters,
            bot_id=self.bot_id,
            turn_number=observation.turn_number,
            timestamp=observation.turn_number,
        )

    def cleanup(self) -> None:
        try:
            self._run_bridge("cleanup", expect_response=False)
        finally:
            if self.sandbox:
                self.sandbox.cleanup()
            shutil.rmtree(self.workdir, ignore_errors=True)


class PythonExecutor(BotExecutor):
    """
    Виконавець Python-ботів, який завжди використовує Docker і відмовляється працювати без нього.
    """

    def __init__(self):
        if docker is None:
            raise RuntimeError("Python executor вимагає встановленого пакета 'docker'.")
        try:
            self.docker_client = docker.from_env()
            self.docker_client.ping()
        except Exception as exc:  # pragma: no cover - залежить від середовища
            raise RuntimeError(f"Docker недоступний для Python-ботів: {exc}") from exc

    def validate_code(self, code: str) -> bool:
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False
        except Exception:
            return False

    def create_bot_instance(self, code: str, bot_id: str) -> BotInterface:
        if not self.docker_client:
            raise RuntimeError("Docker клієнт не ініціалізований, бот не може бути створений.")
        return PythonContainerBot(bot_id, code, self.docker_client)

    def get_supported_language(self) -> str:
        return "python"
