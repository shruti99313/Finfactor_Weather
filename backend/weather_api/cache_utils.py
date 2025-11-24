import time
from collections import OrderedDict
from threading import Lock

class TTL_LRU_Cache:
    def __init__(self, max_entries=200):
        self.max_entries = max_entries
        self.store = OrderedDict()
        self.lock = Lock()

    def _expired(self, cached_at, ttl):
        return (time.time() - cached_at) > ttl

    def get(self, key):
        with self.lock:
            if key not in self.store:
                return None
            value, cached_at, ttl = self.store.pop(key)
            if self._expired(cached_at, ttl):
                return None
            self.store[key] = (value, cached_at, ttl)
            return value, cached_at, ttl

    def put(self, key, value, ttl):
        with self.lock:
            if key in self.store:
                self.store.pop(key)
            self.store[key] = (value, time.time(), ttl)
            while len(self.store) > self.max_entries:
                self.store.popitem(last=False)
