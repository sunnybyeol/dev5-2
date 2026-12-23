"""상한, 만료, 갱신 및 두 제거 정책을 확인한다."""
from main import execute
from store import Store

now = [100.0]
store = Store(clock=lambda: now[0])
def run(line):
    result = execute(line.split(), store)
    print('mini-redis>', line)
    print(result)
    return result

assert run('CONFIG SET maxmemory 6') == 'OK'
assert run('SET a 11') == 'OK'
assert run('SET b 22') == 'OK'
assert run('GET a') == '"11"'
assert run('SET c 33') == 'OK'
assert run('GET b') == '(nil)'
assert run('INFO memory') == 'used_memory:6\nmaxmemory:6\nevicted_keys:1'
assert 'OOM' in run('SET a 123456')
assert run('GET a') == '"11"'
assert run('EXPIRE a 2') == '(integer) 1'
assert run('TTL a') == '(integer) 2'
now[0] += 2
assert run('TTL a') == '(integer) -2'
assert run('TTL c') == '(integer) -1'
assert run('EXPIRE c 5') == '(integer) 1'
assert run('SET c 44') == 'OK'
now[0] += 6
assert run('GET c') == '"44"'
assert run('EXPIRE c 0') == '(integer) 1'
assert run('CONFIG SET maxmemory -1').startswith('(error)')

for policy in ('lru', 'lfu'):
    test = Store(clock=lambda: now[0])
    test.set_limit(6)
    test.set_policy(policy)
    test.set('a', '11')
    test.set('b', '22')
    test.get('a')
    test.get('a')
    test.get('b')
    test.set('c', '33')
    print(policy, '남은 키:', test.map.keys(), '/ 제거:', test.evicted)
    assert test.evicted == 1 and test.used <= 6
print('검증 통과')
