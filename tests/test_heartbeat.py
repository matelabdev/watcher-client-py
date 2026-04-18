# tests/test_heartbeat.py
import threading
import time
import responses as resp_lib
import requests

from matelabdev_watcher.heartbeat import HeartbeatThread


@resp_lib.activate
def test_thread_sends_post():
    resp_lib.add(
        resp_lib.POST,
        "http://watcher.test/api/heartbeat",
        json={"ok": True},
        status=200,
    )

    thread = HeartbeatThread(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=0.05,  # 50ms for fast test
    )
    thread.start()
    time.sleep(0.15)  # let it fire at least once
    thread.stop()
    thread.join(timeout=1)

    assert len(resp_lib.calls) >= 1
    call = resp_lib.calls[0]
    assert call.request.url == "http://watcher.test/api/heartbeat"
    assert call.request.headers["Authorization"] == "Bearer prj_test"
    import json
    body = json.loads(call.request.body)
    assert body["monitor_key"] == "lens-test"
    assert body["status"] == "online"


@resp_lib.activate
def test_thread_does_not_crash_on_http_error():
    resp_lib.add(
        resp_lib.POST,
        "http://watcher.test/api/heartbeat",
        status=500,
    )

    thread = HeartbeatThread(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=0.05,
    )
    thread.start()
    time.sleep(0.15)
    thread.stop()
    thread.join(timeout=1)

    assert not thread.is_alive()


@resp_lib.activate
def test_thread_does_not_crash_on_connection_error():
    resp_lib.add(
        resp_lib.POST,
        "http://watcher.test/api/heartbeat",
        body=requests.exceptions.ConnectionError("timeout"),
    )

    thread = HeartbeatThread(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=0.05,
    )
    thread.start()
    time.sleep(0.15)
    thread.stop()
    thread.join(timeout=1)

    assert not thread.is_alive()


def test_thread_is_daemon():
    thread = HeartbeatThread(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=30,
    )
    assert thread.daemon is True