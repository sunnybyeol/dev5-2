"""메모리 상한과 만료 기능을 제공하는 명령행 프로그램."""
from store import Store


def execute(parts, store):
    store.expire_due()
    if not parts:
        return ''
    original = parts[0]
    command = original.upper()
    if command == 'SET' or command == 'EXPIRE':
        expected = 3
    elif command in ('GET', 'DEL', 'EXISTS', 'TTL', 'INFO'):
        expected = 2
    elif command in ('DBSIZE', 'KEYS'):
        expected = 1
    elif command == 'CONFIG':
        expected = 4
    else:
        return f"(error) ERR unknown command '{original}'"
    if len(parts) != expected:
        return f"(error) ERR wrong number of arguments for '{original}' command"
    if command == 'SET':
        return store.set(parts[1], parts[2])
    if command == 'GET':
        value = store.get(parts[1])
        return '(nil)' if value is None else f'"{value}"'
    if command == 'DEL':
        return f'(integer) {int(store.delete(parts[1]))}'
    if command == 'EXISTS':
        return f'(integer) {int(store.map.exists(parts[1]))}'
    if command == 'DBSIZE':
        return f'(integer) {len(store.map)}'
    if command == 'KEYS':
        keys = store.map.keys()
        return '\n'.join(f'{i}. "{key}"' for i, key in enumerate(keys, 1)) or '(empty array)'
    if command == 'EXPIRE':
        try:
            seconds = int(parts[2])
        except ValueError:
            return '(error) ERR value is not an integer or out of range'
        return f'(integer) {store.expire(parts[1], seconds)}'
    if command == 'TTL':
        return f'(integer) {store.ttl(parts[1])}'
    if command == 'CONFIG':
        if parts[1].upper() != 'SET':
            return '(error) ERR syntax error'
        if parts[2].lower() == 'maxmemory-policy':
            return store.set_policy(parts[3].lower())
        if parts[2].lower() != 'maxmemory':
            return '(error) ERR syntax error'
        try:
            limit = int(parts[3])
        except ValueError:
            limit = -1
        if limit < 0:
            return '(error) ERR value is not an integer or out of range'
        store.set_limit(limit)
        return 'OK'
    if parts[1].lower() != 'memory':
        return '(error) ERR syntax error'
    return (f'used_memory:{store.used}\nmaxmemory:{store.limit}\n'
            f'evicted_keys:{store.evicted}')


def main():
    store = Store()
    while True:
        try:
            parts = input('mini-redis> ').split()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if len(parts) == 1 and parts[0].lower() in ('exit', 'quit'):
            break
        result = execute(parts, store)
        if result:
            print(result)


if __name__ == '__main__':
    main()
