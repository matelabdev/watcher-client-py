# matelabdev_watcher/heartbeat.py
import threading
from typing import Union

import requests


class HeartbeatThread(threading.Thread):
    def __init__(self, master_url: str, token: str, monitor_key: str, interval: Union[int, float] = 30):
        super().__init__(daemon=True)
        self._master_url = master_url.rstrip("/")
        self._token = token
        self._monitor_key = monitor_key
        self._interval = interval
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            self._ping()
            self._stop_event.wait(self._interval)

    def _ping(self) -> None:
        try:
            requests.post(
                f"{self._master_url}/api/heartbeat",
                json={"monitor_key": self._monitor_key, "status": "online"},
                headers={"Authorization": f"Bearer {self._token}"},
                timeout=10,
            )
        except Exception:
            pass