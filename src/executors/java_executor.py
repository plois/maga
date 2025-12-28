"""
Реалізація Java-виконавця (поки в режимі mock) з окремими контейнерами на мову.
"""

import json
import os
import re
import shutil
import tempfile
from typing import Dict, Any, Optional

try:
    import docker
    from docker.errors import ContainerError
except ImportError:  # pragma: no cover - docker може бути відсутнім
    docker = None  # type: ignore
    ContainerError = Exception  # type: ignore

from src.core.interfaces import BotInterface, BotExecutor, GameObservation, BotAction
from src.executors.container_sandbox import ContainerSandbox


def _extract_public_class_name(code: str) -> str:
    match = re.search(r'public\s+class\s+(\w+)', code)
    if not match:
        raise ValueError("Java code must contain a public class declaration.")
    return match.group(1)


class MockJavaBot(BotInterface):
    """Заміна для Java-бота, коли Docker недоступний."""
    
    def __init__(self, bot_id: str):
        self.bot_id = bot_id
        print(f"[JavaExecutor] Використано mock-runner для бота {bot_id}")
    
    def initialize(self, bot_id: str, game_config: Dict[str, Any]) -> None:
        print(f"Mock Java Bot {bot_id} initialized (Docker not available)")
    
    def get_action(self, observation: GameObservation) -> BotAction:
        # Повертаємо просту випадкову дію
        import random
        actions = ['move', 'collect', 'wait']
        action_type = random.choice(actions)
        
        if action_type == 'move':
            direction = random.choice(['up', 'down', 'left', 'right'])
            return BotAction(
                action_type='move',
                parameters={'direction': direction},
                bot_id=self.bot_id,
                turn_number=observation.turn_number,
                timestamp=observation.turn_number
            )
        elif action_type == 'collect':
            return BotAction(
                action_type='collect',
                parameters={},
                bot_id=self.bot_id,
                turn_number=observation.turn_number,
                timestamp=observation.turn_number
            )
        else:
            return BotAction(
                action_type='wait',
                parameters={},
                bot_id=self.bot_id,
                turn_number=observation.turn_number,
                timestamp=observation.turn_number
            )
    
    def cleanup(self) -> None:
        print(f"Mock Java Bot {self.bot_id} cleaning up")


class JavaContainerBot(BotInterface):
    """Повноцінна контейнеризована реалізація Java-бота."""
    
    BRIDGE_TEMPLATE = r"""
import javax.script.ScriptEngine;
import javax.script.ScriptEngineManager;
import javax.script.SimpleBindings;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;
import java.util.HashMap;
import java.util.Map;

public class JavaBotBridge {{
    private static final String STATE_PATH = "/bot/java_bot_state.bin";
    private static final ScriptEngine ENGINE = new ScriptEngineManager().getEngineByName("javascript");
    private static final String BOT_CLASS = "__BOT_CLASS__";
    private Object botInstance;

    static {{
        // Прибираємо попередження Nashorn про майбутнє вилучення
        System.setProperty("nashorn.args", "--no-deprecation-warning");
    }}

    public static void main(String[] args) throws Exception {{
        if (args.length == 0) {{
            throw new IllegalArgumentException("Command is required");
        }}
        String payloadRaw = System.getenv("BOT_PAYLOAD");
        Map<String, Object> payload = parseJson(payloadRaw == null ? "{{}}" : payloadRaw);
        JavaBotBridge bridge = new JavaBotBridge();
        Map<String, Object> response = bridge.handle(args[0], payload);
        if (response != null) {{
            System.out.println(toJson(response));
        }} else {{
            System.out.println("");
        }}
    }}

    private Map<String, Object> handle(String command, Map<String, Object> payload) throws Exception {{
        Object bot = loadBotInstance();
        Class<?> botClass = Class.forName(BOT_CLASS);
        switch (command) {{
            case "init":
                String botId = payload.get("bot_id") == null ? "" : payload.get("bot_id").toString();
                Map<String, Object> cfg = asMap(payload.get("game_config"));
                botClass.getMethod("initialize", String.class, Map.class).invoke(bot, botId, cfg);
                saveBotInstance(bot);
                Map<String, Object> initResp = new HashMap<>();
                initResp.put("status", "ok");
                return initResp;
            case "action":
                Map<String, Object> obs = asMap(payload.get("observation"));
                Object action = botClass.getMethod("getAction", Map.class).invoke(bot, obs);
                saveBotInstance(bot);
                Map<String, Object> actionResp = new HashMap<>();
                actionResp.put("action", action);
                return actionResp;
            case "cleanup":
                try {{
                    botClass.getMethod("cleanup").invoke(bot);
                }} catch (NoSuchMethodException ignored) {{
                }}
                deleteState();
                Map<String, Object> cleanupResp = new HashMap<>();
                cleanupResp.put("status", "ok");
                return cleanupResp;
            default:
                throw new IllegalArgumentException("Unsupported command: " + command);
        }}
    }}

    private Object loadBotInstance() throws Exception {{
        if (botInstance != null) {{
            return botInstance;
        }}
        File stateFile = new File(STATE_PATH);
        if (stateFile.exists()) {{
            try (ObjectInputStream ois = new ObjectInputStream(new FileInputStream(stateFile))) {{
                botInstance = ois.readObject();
                return botInstance;
            }} catch (Exception ex) {{
                System.err.println("Failed to restore Java bot state: " + ex.getMessage());
                stateFile.delete();
            }}
        }}
        Class<?> botClass = Class.forName(BOT_CLASS);
        botInstance = botClass.getDeclaredConstructor().newInstance();
        return botInstance;
    }}

    private void saveBotInstance(Object bot) {{
        if (!(bot instanceof Serializable)) {{
            return; // не зберігаємо, якщо бот не підтримує Serializable
        }}
        try (ObjectOutputStream oos = new ObjectOutputStream(new FileOutputStream(STATE_PATH))) {{
            oos.writeObject(bot);
        }} catch (Exception ex) {{
            System.err.println("Failed to persist Java bot state: " + ex.getMessage());
        }}
    }}

    private void deleteState() {{
        File stateFile = new File(STATE_PATH);
        if (stateFile.exists()) {{
            stateFile.delete();
        }}
    }}

    @SuppressWarnings("unchecked")
    private static Map<String, Object> parseJson(String json) throws Exception {{
        if (ENGINE == null) {{
            throw new IllegalStateException("JavaScript engine is not available in this JDK.");
        }}
        SimpleBindings bindings = new SimpleBindings();
        bindings.put("jsonString", json);
        Object raw = ENGINE.eval("Java.asJSONCompatible(JSON.parse(jsonString))", bindings);
        if (raw instanceof Map) {{
            return (Map<String, Object>) raw;
        }}
        return new HashMap<>();
    }}

    @SuppressWarnings("unchecked")
    private static Map<String, Object> asMap(Object candidate) {{
        if (candidate instanceof Map) {{
            return (Map<String, Object>) candidate;
        }}
        return new HashMap<>();
    }}

    private static String toJson(Object value) {{
        if (value == null) {{
            return "null";
        }}
        if (value instanceof String) {{
            return "\"" + escape((String) value) + "\"";
        }}
        if (value instanceof Number || value instanceof Boolean) {{
            return String.valueOf(value);
        }}
        if (value instanceof Map) {{
            StringBuilder builder = new StringBuilder();
            builder.append("{{");
            boolean first = true;
            for (Map.Entry<?, ?> entry : ((Map<?, ?>) value).entrySet()) {{
                if (!first) {{
                    builder.append(",");
                }}
                first = false;
                builder.append("\"").append(escape(String.valueOf(entry.getKey()))).append("\":");
                builder.append(toJson(entry.getValue()));
            }}
            builder.append("}}");
            return builder.toString();
        }}
        if (value instanceof Iterable) {{
            StringBuilder builder = new StringBuilder();
            builder.append("[");
            boolean first = true;
            for (Object item : (Iterable<?>) value) {{
                if (!first) {{
                    builder.append(",");
                }}
                first = false;
                builder.append(toJson(item));
            }}
            builder.append("]");
            return builder.toString();
        }}
        return "\"" + escape(String.valueOf(value)) + "\"";
    }}

    private static String escape(String input) {{
        return input.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r");
    }}
}
"""

    def __init__(self, bot_id: str, code: str, docker_client, image: str = "openjdk:11-jdk-slim"):
        self.bot_id = bot_id
        self.docker_client = docker_client
        self.image = image
        self.class_name = _extract_public_class_name(code)
        self.workdir = tempfile.mkdtemp(prefix=f"javabot_{bot_id}_")
        self._write_file(f"{self.class_name}.java", code)
        bridge_source = (
            self.BRIDGE_TEMPLATE.replace("__BOT_CLASS__", self.class_name)
            .replace("{{", "{")
            .replace("}}", "}")
        )
        self._write_file("JavaBotBridge.java", bridge_source)
        self.sandbox = ContainerSandbox(
            docker_client=self.docker_client,
            language="java",
            bot_id=bot_id,
            image=self.image,
            host_workdir=self.workdir,
            container_workdir="/bot",
            volumes={self.workdir: {'bind': '/bot', 'mode': 'rw'}},
            network_disabled=True,
        )
        self._compile_sources([f"{self.class_name}.java", "JavaBotBridge.java"])
    
    def _write_file(self, filename: str, content: str) -> None:
        path = os.path.join(self.workdir, filename)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    
    def _compile_sources(self, files) -> None:
        command = ["javac"] + list(files)
        self.sandbox.exec(command)
    
    def _run_bridge(self, command: str, payload: Optional[Dict[str, Any]] = None, expect_response: bool = True) -> Dict[str, Any]:
        env = {}
        if payload is not None:
            env["BOT_PAYLOAD"] = json.dumps(payload)
        decoded_raw = self.sandbox.exec(
            ["java", "-Dnashorn.args=--no-deprecation-warning", "JavaBotBridge", command],
            environment=env,
        ).decode()
        # Відфільтровуємо можливі попередження Nashorn, беремо останній непорожній рядок
        decoded = ""
        for line in decoded_raw.splitlines():
            line = line.strip()
            if line:
                decoded = line
        if not expect_response:
            return {}
        if not decoded:
            raise RuntimeError("Java bridge повернула порожню відповідь.")
        try:
            return json.loads(decoded)
        except json.JSONDecodeError as exc:
            # Якщо вивід містить домішки, пробуємо витягнути JSON-підрядок
            import re
            match = re.search(r"{.*}", decoded, re.DOTALL)
            if match:
                candidate = match.group(0)
                try:
                    return json.loads(candidate)
                except Exception:
                    pass
            snippet = decoded[:200]
            raise RuntimeError(f"Некоректний JSON від Java-бота ({command}): {snippet}") from exc
    
    def initialize(self, bot_id: str, game_config: Dict[str, Any]) -> None:
        self._run_bridge("init", {"bot_id": bot_id, "game_config": game_config or {}}, expect_response=False)
    
    def get_action(self, observation: GameObservation) -> BotAction:
        payload = {
            "observation": {
                **observation.game_state,
                "turn_number": observation.turn_number,
                "player_id": observation.player_id,
                "available_actions": observation.available_actions,
                "metadata": observation.metadata or {},
            }
        }
        response = self._run_bridge("action", payload)
        action_payload = response.get("action", {})
        if isinstance(action_payload, dict):
            action_type = action_payload.get("action_type", "wait")
            parameters = action_payload.get("parameters", {})
        else:
            action_type = str(action_payload)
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


class JavaExecutor(BotExecutor):
    """Виконавець Java-ботів на Docker (поки із мок-логікою)."""

    def __init__(self):
        self.docker_client = None
        self.docker_available = False
        # Образ Java можна перевизначити через env JAVA_EXECUTOR_IMAGE
        # (для Windows/desktop середовищ, де openjdk:11-jdk-slim може бути недоступним).
        self.java_image = os.getenv("JAVA_EXECUTOR_IMAGE", "eclipse-temurin:11-jdk")
        if docker is None:
            print("Warning: docker SDK not installed; Java bots will fall back to host mock.")
            return
        try:
            self.docker_client = docker.from_env()
            self.docker_client.ping()
            self.docker_available = True
        except Exception as e:
            print(f"Warning: Docker not available for Java execution: {e}")
            self.docker_client = None
            self.docker_available = False
    
    def validate_code(self, code: str) -> bool:
        """Базово перевіряє код бота на синтаксичні помилки."""
        if not self.docker_available:
            print("Warning: Java validation skipped - Docker not available")
            return True  # Дозволяємо Java-ботів навіть без Docker
        try:
            class_name = _extract_public_class_name(code)
        except ValueError as exc:
            print(f"Java validation error: {exc}")
            return False

        required_methods = ["initialize", "getAction", "cleanup"]
        if not all(method in code for method in required_methods):
            print("Java bot missing required methods")
            return False

        temp_dir = tempfile.mkdtemp()
        temp_file = os.path.join(temp_dir, f"{class_name}.java")
        try:
            with open(temp_file, "w") as f:
                f.write(code)
            # Пробуємо скомпілювати код у Docker для швидкої перевірки синтаксису
            container = self.docker_client.containers.run(
                self.java_image,
                f"javac {class_name}.java",
                volumes={temp_dir: {"bind": "/tmp", "mode": "rw"}},
                working_dir="/tmp",
                detach=True,
            )
            result = container.wait()
            container.remove()
            return result.get("StatusCode", 1) == 0
        except Exception as e:
            print(f"Java validation error: {e}")
            # Якщо компіляція у Docker не вдалася — все одно дозволяємо бот, але як мок
            return True
        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def create_bot_instance(self, code: str, bot_id: str) -> BotInterface:
        """Створює інстанс бота з переданого коду."""
        if self.docker_available and self.docker_client:
            try:
                return JavaContainerBot(bot_id, code, self.docker_client, self.java_image)
            except Exception as exc:
                print(f"[JavaExecutor] Не вдалося створити контейнер для {bot_id}: {exc}. Використовую мок-ранер.")
        print(f"[JavaExecutor] Docker недоступний для {bot_id}, запускаємо mock-runner.")
        return MockJavaBot(bot_id)
    
    def get_supported_language(self) -> str:
        """Повертає мову, яку підтримує цей виконавець."""
        return "java"
