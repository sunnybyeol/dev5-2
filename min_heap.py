"""우선순위가 작은 항목부터 꺼내는 배열 기반 최소 힙."""


class MinHeap:
    def __init__(self):
        self.items = []

    def __len__(self):
        return len(self.items)

    def push(self, priority, value):
        self.items.append((priority, value))
        i = len(self.items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.items[parent][0] <= self.items[i][0]:
                break
            self.items[parent], self.items[i] = self.items[i], self.items[parent]
            i = parent

    def peek(self):
        if len(self.items) == 0:
            raise IndexError('빈 힙입니다')
        return self.items[0]

    def pop(self):
        if len(self.items) == 0:
            raise IndexError('빈 힙입니다')
        result = self.items[0]
        last = self.items.pop()
        if len(self.items) > 0:
            self.items[0] = last
            i = 0
            while True:
                left = 2 * i + 1
                right = left + 1
                smallest = i
                if left < len(self.items) and self.items[left][0] < self.items[smallest][0]:
                    smallest = left
                if right < len(self.items) and self.items[right][0] < self.items[smallest][0]:
                    smallest = right
                if smallest == i:
                    break
                self.items[i], self.items[smallest] = self.items[smallest], self.items[i]
                i = smallest
        return result
