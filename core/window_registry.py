from dataclasses import dataclass


@dataclass(slots=True)
class WindowRecord:
    selected: bool
    title: str
    hwnd: str
    auction_page: str
    scroll_page: str


class WindowRegistry:
    """In-memory placeholder registry for scanned windows."""

    def __init__(self):
        self._records: list[WindowRecord] = []

    def add(self, record: WindowRecord) -> None:
        self._records.append(record)

    def clear(self) -> None:
        self._records.clear()

    def records(self) -> list[WindowRecord]:
        return list(self._records)

    def count(self) -> int:
        return len(self._records)
