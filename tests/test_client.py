# tests/test_client.py
import time
import responses as resp_lib

from matelabdev_watcher import WatcherClient


def test_client_start_spawns_daemon_thread():
    client = WatcherClient(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=30,
    )
    assert client._thread is None
    client.start()
    assert client._thread is not None
    assert client._thread.is_alive()
    assert client._thread.daemon is True
    client.stop()


def test_client_start_is_idempotent():
    client = WatcherClient(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=30,
    )
    client.start()
    thread_id = id(client._thread)
    client.start()  # second call — should not spawn a new thread
    assert id(client._thread) == thread_id
    client.stop()


def test_client_stop_terminates_thread():
    client = WatcherClient(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=0.05,
    )
    client.start()
    client.stop()
    client._thread.join(timeout=1)
    assert not client._thread.is_alive()


@resp_lib.activate
def test_client_ping_sends_heartbeat():
    resp_lib.add(
        resp_lib.POST,
        "http://watcher.test/api/heartbeat",
        json={"ok": True},
        status=200,
    )

    client = WatcherClient(
        master_url="http://watcher.test",
        token="prj_test",
        monitor_key="lens-test",
        interval=30,
    )
    client.ping()

    assert len(resp_lib.calls) == 1