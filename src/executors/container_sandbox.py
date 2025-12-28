"""
Допоміжний шар для управління довгоживучими Docker-контейнерами під кожну мову/бота.
"""

from __future__ import annotations

import uuid
import shlex
from typing import Dict, Optional, Sequence

try:
    import docker
    from docker.errors import NotFound
except ImportError:  # pragma: no cover - docker може бути відсутнім на середовищі запуску
    docker = None  # type: ignore
    NotFound = Exception  # type: ignore


class ContainerSandbox:
    """
    Невеликий враппер над контейнером, який живе стільки, скільки й бот.
    Надає зручні exec/cleanup-методи, щоб виконавці зосередилися на логіці мови.
    """

    def __init__(
        self,
        docker_client,
        *,
        language: str,
        bot_id: str,
        image: str,
        host_workdir: str,
        container_workdir: str = "/bot",
        volumes: Optional[Dict[str, Dict[str, str]]] = None,
        network_disabled: bool = True,
    ):
        if docker_client is None:
            raise RuntimeError("Docker client is not available for sandbox creation.")

        self.docker_client = docker_client
        self.language = language
        self.bot_id = bot_id
        self.image = image
        self.host_workdir = host_workdir
        self.container_workdir = container_workdir
        self.volumes = volumes or {}
        self.network_disabled = network_disabled
        suffix = uuid.uuid4().hex[:6]
        self.name = f"bot-{bot_id}-lang-{language}-{suffix}"
        self.container = self._start_container()

    def _start_container(self):
        try:
            existing = self.docker_client.containers.get(self.name)
            existing.remove(force=True)
        except NotFound:
            pass
        volumes = self.volumes or {}
        if not volumes and self.host_workdir:
            volumes = {
                self.host_workdir: {'bind': self.container_workdir, 'mode': 'rw'}
            }
        return self.docker_client.containers.run(
            self.image,
            ["sh", "-c", "touch /bot/exec.log && tail -F /bot/exec.log"],
            name=self.name,
            volumes=volumes,
            network_disabled=self.network_disabled,
            detach=True,
            working_dir=self.container_workdir,
        )

    def exec(
        self,
        command: Sequence[str],
        *,
        environment: Optional[Dict[str, str]] = None,
        workdir: Optional[str] = None,
    ) -> bytes:
        # Виконуємо команду через sh -c, дублюючи вивід у /bot/exec.log, який читає tail у stdout контейнера
        shell_cmd = " ".join(shlex.quote(part) for part in command)
        shell_cmd = f"{shell_cmd} 2>&1 | tee -a /bot/exec.log"
        exec_id = self.docker_client.api.exec_create(
            self.container.id,
            ["sh", "-c", shell_cmd],
            environment=environment,
            workdir=workdir or self.container_workdir,
        )
        output = self.docker_client.api.exec_start(exec_id)
        # Проксілюємо stdout exec-команди у лог застосунку для зручного дебагу
        if output:
            try:
                decoded = output.decode(errors="ignore").strip()
                if decoded:
                    joined = " ".join(command)
                    print(f"[ContainerSandbox][{self.bot_id}/{self.language}] {joined} -> {decoded}")
            except Exception:
                pass
        inspect = self.docker_client.api.exec_inspect(exec_id)
        exit_code = inspect.get("ExitCode", 0)
        if exit_code != 0:
            joined = " ".join(command)
            snippet = output.decode(errors="ignore").strip()
            raise RuntimeError(f"Команда '{joined}' завершилась з кодом {exit_code}: {snippet}")
        return output

    def cleanup(self) -> None:
        if not self.container:
            return
        try:
            self.container.remove(force=True)
        except Exception:
            pass
        finally:
            self.container = None

