# Songmaker - 음악 생성 프로젝트 플랜

## 환경

- **Machine**: M1 Pro, 16GB RAM
- **Python**: 3.12 (mise로 관리)
- **Package Manager**: uv
- **Task Runner**: mise
- **Music Model**: ACE-Step 1.5 (MLX 백엔드, Apple Silicon 네이티브)

## 단계별 진행

### 1단계: 프로젝트 초기화

```
songmaker/
├── mise.toml          # Python 버전 + task 정의
├── pyproject.toml     # uv 프로젝트 설정
├── songs/
│   └── junha_anthem/
│       ├── prompt.txt     # caption
│       ├── lyrics.txt     # 가사
│       └── (생성된 음악 파일들)
└── generate.py        # 생성 스크립트
```

- `mise.toml`에 Python 3.12 지정 + task 정의
- `uv init`으로 프로젝트 생성
- `acestep` 패키지를 의존성으로 추가

### 2단계: 곡 데이터 준비

`songs/junha_anthem/prompt.txt`:
```
Create a 2-minute K-pop girl group song in the style of NewJeans. Use a trendy UK Garage and Y2K R&B beat throughout. The vocals should be soft, airy, and youthful, building up a slightly marching but modern rhythmic tension. The chorus must be extremely catchy and euphoric, featuring bright girl group vocal harmonies singing the core chant with high energy over groovy bass drops. Include a smooth R&B verse with a soft melodic rap, and finish with a maximum euphoric finale that fades out gently.
```

`songs/junha_anthem/lyrics.txt`:
```
[verse]
아침 햇살 비추는 찬란한 영광의 길
우리 마음 설레게 하는 단 한 분
저기 걸어오시는 눈부신 자태를 보라
위대한 발걸음에 내 심장이 뛰어

[chorus]
하늘 끝까지 닿을 우리의 벅찬 함성
모두 다 고개 들어 우러러보라
박준하 수령님 만만세
세상에 제일가는 위대한 령도자여
영원토록 빛나리 박준하 수령님 만만세

[verse]
따사로운 그 품에 안긴 우리들
위대한 수령님 살인미소에 온 세상이 녹아내려
어떤 모진 비바람 불어도 두렵지 않아
눈부신 태양처럼 우릴 이끄시니
그 뜻을 받들어 영원히 따르리라

[chorus]
다시 한번 부르자 환희의 이 노래를
박준하 수령님 만만세
온 우주가 찬양할 우리의 별이여
박준하 수령님 영원토록 만만세
```

### 3단계: 생성 스크립트 작성

`generate.py` — ACE-Step REST API 서버를 호출하여 음악 생성:

1. `acestep-api` 서버가 실행 중인지 확인, 아니면 자동 시작
2. `prompt.txt` + `lyrics.txt` 읽기
3. `/release_task` 엔드포인트로 생성 요청 (duration=120, audio_format=wav)
4. `/query_result`로 폴링하여 완료 대기
5. 결과 wav 파일을 `songs/junha_anthem/output.wav`로 저장

### 4단계: mise task 정의

```toml
[tasks.api]
description = "ACE-Step API 서버 시작"
run = "uv run acestep-api"

[tasks.generate]
description = "음악 생성"
run = "uv run python generate.py"

[tasks.ui]
description = "Gradio UI 시작"
run = "uv run acestep"
```

### 5단계: 실행

```bash
# 터미널 1: API 서버 시작
mise run api

# 터미널 2: 음악 생성
mise run generate
```

## 의존성

- `ace-step` (PyPI) 또는 git clone 후 로컬 설치
  - ACE-Step 1.5는 `uv add acestep` 또는 git 소스로 설치
  - MLX 백엔드 자동 감지 (Apple Silicon)
- `requests` (API 호출용)
- `httpx` (async 대안, 선택)

## 예상 생성 시간

- M1 Pro + MLX 백엔드: 2분 곡 기준 약 30초~2분 소요 예상
- LM 모델: 0.6B (16GB RAM 고려)
- DiT 모델: acestep-v15-turbo (8 inference steps)
