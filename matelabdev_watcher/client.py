# matelabdev_watcher/client.py
from __future__ import annotations

from .heartbeat import HeartbeatThread


class WatcherClient:
    def __init__(
        self,
        master_url: str,
        token: str,
        monitor_key: str,
        interval: int = 30,
    ) -> None:
        self._master_url = master_url
        self._token = token
        self._monitor_key = monitor_key
        self._interval = interval
        self._thread: HeartbeatThread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = HeartbeatThread(
            master_url=self._master_url,
            token=self._token,
            monitor_key=self._monitor_key,
            interval=self._interval,
        )
        self._thread.start()

    def stop(self) -> None:
        if self._thread is not None:
            self._thread.stop()

    def ping(self) -> None:
        HeartbeatThread(
            master_url=self._master_url,
            token=self._token,
            monitor_key=self._monitor_key,
            interval=self._interval,
        )._ping()