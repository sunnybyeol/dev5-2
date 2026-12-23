"""사용 순서, 바이트 상한과 만료 시간을 관리한다."""
import math
import time
from hash_map import HashMap
from linked_list import LinkedList
from min_heap import MinHeap


class Entry:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.size = len(key.encode('utf-8')) + len(value.encode('utf-8'))
        self.node = None
        self.deadline = None
        self.version = 0
        self.hits = 1


class Store:
    def __init__(self, clock=time.monotonic):
        self.map = HashMap()
        self.order = LinkedList()
        self.expirations = MinHeap()
        self.clock = clock
        self.used = self.limit = self.evicted = self.version = 0
        self.policy = 'lru'

    def _remove(self, entry):
        self.map.delete(entry.key)
        self.order.remove(entry.node)
        self.used -= entry.size

    def _touch(self, entry):
        self.order.move_to_front(entry.node)
        entry.hits += 1

    def _victim(self, protected=None):
        node = self.order.tail
        if node.value is protected:
            node = node.prev
        if self.policy == 'lfu':
            current = self.order.tail
            while current is not None:
                if current.value is not protected and current.value.hits < node.value.hits:
                    node = current
                current = current.prev
        return node.value

    def _trim(self, protected=None):
        while self.limit and self.used > self.limit and len(self.order):
            self._remove(self._victim(protected))
            self.evicted += 1

    def set_limit(self, limit):
        self.limit = limit
        self._trim()

    def set_policy(self, policy):
        if policy not in ('lru', 'lfu'):
            return '(error) ERR syntax error'
        self.policy = policy
        return 'OK'

    def set(self, key, value):
        entry = Entry(key, value)
        if self.limit and entry.size > self.limit:
            return "(error) OOM command not allowed when used_memory > 'maxmemory'"
        old = self.map.get(key)
        if old is not None:
            entry.hits = old.hits + 1
            self._remove(old)
        entry.node = self.order.appendleft(entry)
        self.map.set(key, entry)
        self.used += entry.size
        self._trim(entry)
        return 'OK'

    def get(self, key):
        entry = self.map.get(key)
        if entry is None:
            return None
        self._touch(entry)
        return entry.value

    def delete(self, key):
        entry = self.map.get(key)
        if entry is None:
            return False
        self._remove(entry)
        return True

    def expire(self, key, seconds):
        entry = self.map.get(key)
        if entry is None:
            return 0
        if seconds <= 0:
            self._remove(entry)
            return 1
        self.version += 1
        entry.version = self.version
        entry.deadline = self.clock() + seconds
        self.expirations.push(entry.deadline, (key, entry.version))
        return 1

    def ttl(self, key):
        entry = self.map.get(key)
        if entry is None:
            return -2
        if entry.deadline is None:
            return -1
        return max(0, math.ceil(entry.deadline - self.clock()))

    def expire_due(self):
        """명령 시작 시 만료된 항목만 제거하며 이전 만료 예약은 무시한다."""
        now = self.clock()
        while len(self.expirations) and self.expirations.peek()[0] <= now:
            _, (key, version) = self.expirations.pop()
            entry = self.map.get(key)
            if entry is not None and entry.version == version:
                self._remove(entry)
