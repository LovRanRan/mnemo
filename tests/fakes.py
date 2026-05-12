import fnmatch
from collections.abc import AsyncIterator


class FakeRedis:
    def __init__(self) -> None:
        self.values: dict[str, str] = {}
        self.counts: dict[str, int] = {}
        self.ttls: dict[str, int] = {}

    async def get(self, key: str) -> str | None:
        return self.values.get(key)

    async def set(self, key: str, value: str, ex: int | None = None) -> bool:
        self.values[key] = value
        if ex is not None:
            self.ttls[key] = ex
        return True

    async def delete(self, key: str) -> int:
        existed = key in self.values or key in self.counts
        self.values.pop(key, None)
        self.counts.pop(key, None)
        self.ttls.pop(key, None)
        return int(existed)

    async def scan_iter(self, match: str) -> AsyncIterator[str]:
        keys = set(self.values) | set(self.counts)
        for key in list(keys):
            if fnmatch.fnmatch(key, match):
                yield key

    async def incr(self, key: str) -> int:
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key]

    async def expire(self, key: str, seconds: int) -> bool:
        self.ttls[key] = seconds
        return True

    async def ttl(self, key: str) -> int:
        return self.ttls.get(key, -1)
