# dev5-2 · 메모리 상한과 만료가 있는 Mini Redis

5-1의 키·값 저장소에 메모리 상한, 오래 사용하지 않은 키 제거, 만료 시간을 추가했습니다. 사용 빈도로 제거할 대상을 고르는 LFU도 비교할 수 있습니다.

## 쉽게 이해하기

사물함에 물건을 넣을 때 자리가 부족하면 가장 오래 쓰지 않은 물건부터 꺼냅니다. 물건에 알람을 붙이면 시간이 지난 뒤 다음 명령에서 지웁니다. 해시맵은 물건을 찾고, 연결 리스트는 사용 순서를, 최소 힙은 만료 시각을 관리합니다.

## 준비물

- Python 3.10 이상이 필요합니다. 외부 패키지는 없습니다.
- PowerShell에서 `py -3 --version`으로 버전을 확인하세요.
- 파일을 내려받았다면 `main.py`가 있는 폴더로 이동하세요.

## 따라 하기

### 1. 시작

~~~powershell
cd C:\dev\dev5-2
py -3 main.py
~~~

`mini-redis>` 뒤에 명령을 한 줄씩 입력합니다.

### 2. 상한과 제거 확인

~~~text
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
~~~

키와 값을 UTF-8로 바꾼 바이트 수를 합칩니다. 각 쌍은 3바이트입니다. `GET a`로 a를 최근 사용했으므로 c를 넣을 때 b가 제거됩니다. 상한 0은 무제한입니다. 한 쌍이 상한보다 크면 OOM을 반환하고 기존 값은 유지합니다.

### 3. 만료 확인

이어서 다음을 입력하세요.

~~~text
mini-redis> EXPIRE a 2
(integer) 1
mini-redis> TTL a
(integer) 2
~~~

2초 이상 기다린 뒤 `TTL a`를 입력하면 `(integer) -2`가 나옵니다. 만료가 없는 키는 -1, 없는 키는 -2입니다. 남은 시간은 올림하므로 입력 시점에 따라 숫자가 줄어듭니다. `EXPIRE a 0`은 있는 키를 즉시 삭제합니다. `exit`로 종료하세요.

### 4. 오류 확인

~~~text
mini-redis> CONFIG SET maxmemory -1
(error) ERR value is not an integer or out of range
mini-redis> SET a 123456
(error) OOM command not allowed when used_memory > 'maxmemory'
~~~

두 번째 예시는 상한이 6으로 설정된 상태를 가정합니다. 새로 실행했다면 먼저 상한을 설정하세요.

## 처리 흐름

~~~mermaid
flowchart TD
 A[명령 입력] --> B[만료 힙 확인]
 B --> C[만료 항목 제거]
 C --> D[명령 실행]
 D --> E{상한 초과}
 E -->|예| F[정책에 따라 제거]
 E -->|아니오| G[결과 출력]
 F --> G
 G --> A
~~~

## 코드 설명

| 파일 | 역할 |
| --- | --- |
| `main.py` | 명령과 인자를 구분하고 결과를 출력 |
| `store.py` | 바이트 수, 사용 순서, 제거 정책, 만료 예약 관리 |
| `hash_map.py` | 키로 항목 조회 |
| `linked_list.py` | 최근 사용한 항목을 앞으로 이동 |
| `min_heap.py` | 가장 이른 만료 시각부터 확인 |
| `check.py` | 고정 시계로 경계 조건과 제거 정책 확인 |

만료 시각은 `time.monotonic()` 기준입니다. 값을 덮어쓰면 만료가 해제됩니다. 예약마다 버전을 붙여 오래된 예약이 새 값을 지우지 않게 합니다. 매 명령 시작 시 만료된 항목을 정리하므로 입력이 없을 때는 바로 지워지지 않습니다.

## 보너스 비교

기본 LRU는 가장 오래 사용하지 않은 키를 제거합니다. `CONFIG SET maxmemory-policy lfu`를 입력하면 사용 횟수가 가장 적은 키를 고릅니다. 동률이면 오래 사용하지 않은 키를 고릅니다. LFU는 전체 후보를 순회하므로 제거 후보 탐색에 O(N)이 걸립니다.

LRU는 최근 요청이 중요한 경우에 적합합니다. LFU는 반복 조회가 많은 경우에 유용하지만 예전 사용 횟수가 계속 남습니다. 검증에서는 같은 입력을 두 정책에 적용해 서로 다른 키가 남는지 비교합니다.

## 검증과 기록

~~~powershell
py -3 -X utf8 check.py
~~~

`검증 통과`가 나오면 상한, OOM, 만료 변경, 두 제거 정책의 기본 검사가 끝났습니다. [실제 출력](verification.md)을 참고하세요. 데이터는 종료하면 사라집니다.

## 용어

| 용어 | 뜻 |
| --- | --- |
| LRU | 가장 오래 사용하지 않은 항목부터 제거 |
| LFU | 사용 횟수가 가장 적은 항목부터 제거 |
| TTL | 만료까지 남은 시간 |
| OOM | 한 쌍이 상한보다 커서 저장할 수 없는 상태 |

AI 도움으로 코드와 문서 초안을 작성했습니다. 제출 전 정책 선택 이유와 실행 결과를 직접 확인하세요.
