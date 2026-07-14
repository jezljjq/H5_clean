import logging
from collections import defaultdict
from collections.abc import Callable
from threading import RLock
from typing import Any


EventCallback = Callable[[Any], None]
ErrorHandler = Callable[[str, EventCallback, Exception], None]
LOGGER = logging.getLogger("h5.event_bus")


class EventBus:
    """Thread-safe synchronous topic bus.

    Callbacks run on the publishing thread. UI consumers must cross a Qt signal
    bridge before touching widgets.
    """

    def __init__(self, error_handler: ErrorHandler | None = None):
        self._lock = RLock()
        self._subscribers: dict[str, list[EventCallback]] = defaultdict(list)
        self._error_handler = error_handler or self._log_subscriber_error

    def subscribe(self, topic: str, callback: EventCallback) -> Callable[[], None]:
        with self._lock:
            self._subscribers[topic].append(callback)

        def unsubscribe() -> None:
            with self._lock:
                callbacks = self._subscribers.get(topic, [])
                if callback in callbacks:
                    callbacks.remove(callback)

        return unsubscribe

    def publish(self, topic: str, payload: Any) -> None:
        with self._lock:
            callbacks = tuple(self._subscribers.get(topic, ()))
        for callback in callbacks:
            try:
                callback(payload)
            except Exception as exc:
                self._handle_subscriber_error(topic, callback, exc)

    def _handle_subscriber_error(
        self, topic: str, callback: EventCallback, error: Exception
    ) -> None:
        try:
            self._error_handler(topic, callback, error)
        except Exception:
            LOGGER.exception(
                "EventBus error handler failed for topic %s and subscriber %r",
                topic,
                callback,
            )

    @staticmethod
    def _log_subscriber_error(
        topic: str, callback: EventCallback, error: Exception
    ) -> None:
        LOGGER.error(
            "EventBus subscriber failed on topic %s (%r): %s",
            topic,
            callback,
            error,
            exc_info=(type(error), error, error.__traceback__),
        )
