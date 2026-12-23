"""노드 참조로 삽입, 삭제, 이동하는 이중 연결 리스트."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None
        self.owner = None


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def __len__(self):
        return self.size

    def appendleft(self, value):
        return self._attach(Node(value), True)

    def append(self, value):
        return self._attach(Node(value), False)

    def _attach(self, node, front):
        node.owner = self
        if self.head is None:
            self.head = self.tail = node
        elif front:
            node.next = self.head
            self.head.prev = node
            self.head = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.size += 1
        return node

    def remove(self, node):
        """이미 알고 있는 노드를 양쪽 이웃에서 분리한다."""
        if node is None or node.owner is not self:
            raise ValueError('이 리스트의 노드가 아닙니다')
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next
        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev
        node.prev = node.next = node.owner = None
        self.size -= 1
        return node.value

    def popleft(self):
        return self.remove(self.head)

    def pop(self):
        return self.remove(self.tail)

    def move_to_front(self, node):
        if node is None or node.owner is not self:
            raise ValueError('이 리스트의 노드가 아닙니다')
        if node is not self.head:
            self.remove(node)
            self._attach(node, True)

    def __iter__(self):
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def reversed_values(self):
        node = self.tail
        while node is not None:
            yield node.value
            node = node.prev
