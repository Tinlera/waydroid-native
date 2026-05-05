"""Arka plan iş parçacığı için yardımcı: jeneratör mesajlarını sinyal ile yayar."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any

from PyQt6.QtCore import QObject, QThread, pyqtSignal


class StreamWorker(QObject):
    """Jeneratör tabanlı işlerimizin Qt sinyali ile akmasını sağlar."""

    message = pyqtSignal(str)
    finished = pyqtSignal(bool, str)  # success, error_message

    def __init__(self, factory: Callable[[], Iterable[str]]):
        super().__init__()
        self._factory = factory

    def run(self) -> None:
        try:
            for msg in self._factory():
                self.message.emit(str(msg))
            self.finished.emit(True, "")
        except Exception as e:
            self.finished.emit(False, str(e))


def run_in_thread(parent: QObject, factory: Callable[[], Iterable[str]]) -> tuple[QThread, StreamWorker]:
    thread = QThread(parent)
    worker = StreamWorker(factory)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    worker.finished.connect(worker.deleteLater)
    thread.finished.connect(thread.deleteLater)
    return thread, worker
