# 실행 기록

```powershell
py -3 -X utf8 check.py
```

```text
mini-redis> CONFIG SET maxmemory 6
OK
mini-redis> SET a 11
OK
mini-redis> SET b 22
OK
mini-redis> GET a
"11"
mini-redis> SET c 33
OK
mini-redis> GET b
(nil)
mini-redis> INFO memory
used_memory:6
maxmemory:6
evicted_keys:1
mini-redis> SET a 123456
(error) OOM command not allowed when used_memory > 'maxmemory'
mini-redis> GET a
"11"
mini-redis> EXPIRE a 2
(integer) 1
mini-redis> TTL a
(integer) 2
mini-redis> TTL a
(integer) -2
mini-redis> TTL c
(integer) -1
mini-redis> EXPIRE c 5
(integer) 1
mini-redis> SET c 44
OK
mini-redis> GET c
"44"
mini-redis> EXPIRE c 0
(integer) 1
mini-redis> CONFIG SET maxmemory -1
(error) ERR value is not an integer or out of range
lru 남은 키: ['b', 'c'] / 제거: 1
lfu 남은 키: ['a', 'c'] / 제거: 1
검증 통과
```

