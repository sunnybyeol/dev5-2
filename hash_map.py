"""문자열 키를 체이닝으로 저장하는 해시맵."""

from linked_list import LinkedList


class HashMap:
    def __init__(self, capacity=8):
        if capacity < 1:
            raise ValueError('버킷 수는 1 이상이어야 합니다')
        self.buckets = [None] * capacity
        self.size = 0
        i = 0
        while i < capacity:
            self.buckets[i] = LinkedList()
            i += 1

    def __len__(self):
        return self.size

    @staticmethod
    def hash_key(key):
        """문자 순서를 반영하는 다항 누적값을 계산한다."""
        result = 0
        for char in key:
            result = (result * 31 + ord(char)) % 4294967296
        return result

    def bucket_index(self, key):
        return self.hash_key(key) % len(self.buckets)

    def _find(self, key):
        node = self.buckets[self.bucket_index(key)].head
        while node is not None:
            if node.value[0] == key:
                return node
            node = node.next
        return None

    def set(self, key, value):
        node = self._find(key)
        if node is not None:
            node.value = (key, value)
            return
        self.buckets[self.bucket_index(key)].append((key, value))
        self.size += 1
        if self.size / len(self.buckets) > 0.75:
            self._resize()

    def _resize(self):
        """새 버킷 배열에 모든 항목을 새 인덱스로 옮긴다."""
        old = self.buckets
        capacity = len(old) * 2
        self.buckets = [None] * capacity
        i = 0
        while i < capacity:
            self.buckets[i] = LinkedList()
            i += 1
        i = 0
        while i < len(old):
            for key, value in old[i]:
                self.buckets[self.bucket_index(key)].append((key, value))
            i += 1

    def get(self, key):
        node = self._find(key)
        return None if node is None else node.value[1]

    def exists(self, key):
        return self._find(key) is not None

    def delete(self, key):
        node = self._find(key)
        if node is None:
            return False
        self.buckets[self.bucket_index(key)].remove(node)
        self.size -= 1
        return True

    def keys(self):
        result = []
        i = 0
        while i < len(self.buckets):
            for key, _ in self.buckets[i]:
                result.append(key)
            i += 1
        return result
