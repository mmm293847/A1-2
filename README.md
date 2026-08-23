# README
---

## 1. 프로그램 개요

### 1-1. 프로그램 소개

```
날짜를 입력하면 LLM을 통해 국내 여행지를 추천하고,
추천된 지역의 맛집 정보를 검색한 뒤 최종 여행 리포트를 생성하는 프로그램
```

### 1-2. 주요 기능 목록

```
1. LLM으로 여행지 추천
2. Kakao API를 이용한 맛집 검색
3. LLM을 이용한 최종 여행 리포트 생성
4. 추천 결과 및 맛집 데이터를 JSON 파일로 저장
5. 최종 여행 리포트를 Markdown 파일로 저장
6. API 오류 및 데이터 오류를 기록하고 가능한 경우 프로그램을 계속 진행
```

### 1-3. 사용한 API

```
- LLM API: Gemini API
- 지도/장소 API: Kakao Local API
```

---

## 2. 실행 환경

### 2-1. Python 버전

```
3.14.7
```

### 2-2. 필요한 라이브러리 (의존성)

> 💡 *설치해야 하는 패키지 목록*
> 

```
pip install openai
pip install python-dotenv
pip install requests
```

```
- openai: Gemini API를 OpenAI 호환 API 방식으로 호출
- python-dotenv: .env 파일에 저장된 API 키를 환경변수로 불러오기
- requests: Kakao Local API에 HTTP 요청을 보내 맛집 정보 검색
```

`argparse`, `json`, `os`, `sys`, `datetime`은 Python에 기본으로 포함된 표준 라이브러리이므로 별도의 설치가 필요하지 않습니다.

---

## 3. API 키 설정 방법 ⚠️

> 💡 *이 섹션은 과제 필수 항목입니다. API 키를 코드에 직접 쓰지 않고 환경변수/.env로 관리하는 방법을 설명하세요.*
> 

### 3-1. 필요한 API 키 목록

```
- GEMINI_API_KEY
- KAKAO_API_KEY
```

### 3-2. .env 파일로 설정하는 방법

> 💡 프로젝트 루트에 `.env` 파일을 생성하고 다음과 같이 작성합니다.
> 

```
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
KAKAO_API_KEY=YOUR_KAKAO_API_KEY_HERE
```

실제 API 키는 위의 예시 값 대신 본인의 API 키를 입력합니다.

### 3-3. 환경변수로 직접 설정하는 방법

**macOS / Linux**

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
export KAKAO_API_KEY="YOUR_KAKAO_API_KEY_HERE"
```

**Windows PowerShell**

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE"
$env:KAKAO_API_KEY="YOUR_KAKAO_API_KEY_HERE"
```

### 3-4. .gitignore 설정

> 💡 *.env 파일이 Git에 올라가지 않도록 .gitignore에 추가해야 한다고 안내하세요.*
> 

```
 *.env 파일이 Git에 올라가지 않도록 .gitignore에 '.env' 추가*
```

---

## 4. 실행 방법

### 4-1. 기본 실행 명령어

> 💡 터미널에서 다음 명령어로 프로그램을 실행합니다.
`--date` 옵션은 필수입니다.
> 

```bash
python travel_planner.py --date YYYY-MM-DD
```

예를 들어 2026년 8월 25일의 여행지를 추천받으려면 다음과 같이 실행합니다.

```
python travel_planner.py --date 2026-08-25
```

### 4-2. 입력 옵션 설명

> 💡 *--date 옵션이 뭔지, 형식이 어떻게 되는지(YYYY-MM-DD) 표로 정리하거나 설명하세요.*
> 

| 옵션 | 필수 여부 | 형식 | 설명 |
| --- | --- | --- | --- |
| `--date` | 필수 | `YYYY-MM-DD` | 여행 날짜 입력 |

### 4-3. 잘못된 날짜 형식 입력 시 동작

> 💡 `--date`에 잘못된 날짜 형식을 입력하면 사용법을 출력하고 날짜 형식 오류 메시지를 표시한 후 프로그램을 종료합니다.
> 

```
def parse_args():
    parser = argparse.ArgumentParser(description="국내 여행 추천 프로그램")
    parser.add_argument("--date", required=True, help="여행 날짜 (YYYY-MM-DD)")
    args = parser.parse_args()

    # 날짜 형식 검증
    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        parser.print_help()
        print("\n❌ 날짜 형식 오류: YYYY-MM-DD 형식으로 입력하세요.")
        sys.exit(1)

    return args
```

### 4-4. 실행 예시 (터미널 출력 화면)

> 💡 정상적으로 실행되는 경우 다음과 같은 진행 로그가 출력됩니다.
실제 추천 결과나 API 응답에 따라 추가적인 오류 메시지가 출력될 수 있습니다.
> 

```
✅ API 키 확인 완료
[1/3] 1차 추천 생성 중(LLM)...
[2/3] 맛집 검색 중(지도/장소 API)...
[3/3] 최종 리포트 생성 중(LLM)...
  - JSON 저장: results/2026-08-25_data.json
  - 리포트 저장: results/2026-08-25_travel_plan.md

완료! results/2026-08-25_travel_plan.md 를 확인하세요.

```

---

## 5. 결과물 확인 방법

### 5-1. 결과 파일 저장 위치

> 💡 프로그램을 실행하면 프로젝트 폴더 안에 results 폴더가 자동으로 생성됩니다.
입력한 날짜를 기준으로 JSON 파일과 Markdown 파일이 생성됩니다.
> 

```
results/
```

예를 들어 `2026-08-25`를 입력하면 다음과 같은 파일이 생성됩니다.

```
results/2026-08-25_data.json
results/2026-08-25_travel_plan.md
```

### 5-2. 생성되는 파일 목록

| 파일명 예시 | 설명 |
| --- | --- |
| YYYY-MM-DD_data.json | LLM의 1차 여행지 추천 결과, 맛집 검색 결과, 오류 목록을 저장하는 JSON 파일 |
| YYYY-MM-DD_travel_plan_md | 최종 여행 리포트를 저장하는 Markdown 파일 |

### 5-3. 원본 JSON 구조 설명

> 💡 JSON 파일에는 크게 `recommendation`, `restaurants`, `errors` 세 가지 정보가 저장됩니다.
> 

```
  "recommendation": {
    "recommended_city": "도시명",
    "weather": "날짜 기반 날씨 분석",
    "events": [
      "확인 필요"
    ],
    "reason": "도시 추천 이유."
  },
  "restaurants": [
    {
      "name": "맛집 이름",
      "address": "주소",
      "category": "음식 카테고리",
      "url": "지도 url",
      "x": "x 좌표",
      "y": "y 좌표"
```

### 5-4. 최종 리포트(.md) 구성 항목

> 💡 최종 Markdown 리포트에는 다음과 같은 항목이 포함됩니다.
`1일 일정 제안`은 추천 지역의 관광지를 중심으로 오전, 오후, 저녁 등의 일정이 제안될 수 있습니다.
> 

```
# 국내 여행 추천 리포트

## 추천 지역

## 추천 이유

## 날씨 요약

## 행사/축제

## 맛집 추천

## 1일 일정 제안

## 오류 요약

```

---

## 6. 오류 상황별 동작 안내

### 6-1. API 키가 설정되지 않은 경우

```
필요한 API 키가 환경변수 또는 .env에 설정되어 있지 않으면 프로그램은 즉시 종료됩니다.

❌ 오류: GEMINI_API_KEY가 설정되지 않았습니다.
👉 .env 파일에 키를 추가하거나 환경변수를 설정하세요.

GEMINI_API_KEY 또는 KAKAO_API_KEY 중 하나라도 설정되어 있지 않으면 프로그램이 종료됩니다.
```

### 6-2. 지도/장소 API 인증 실패(401/403) 또는 네트워크 오류

```
Kakao API 요청에 실패하더라도 프로그램 전체가 종료되지 않습니다.

맛집 검색 오류를 errors 배열에 기록하고 맛집 데이터는 빈 목록으로 처리한 뒤 최종 리포트 생성을 계속 진행합니다.

- ❌ 맛집 API HTTP 오류
- 맛집 섹션은 '데이터 없음'으로 처리하고 계속 진행합니다.

네트워크 요청 오류가 발생한 경우에도 오류 내용을 기록하고 다음 단계로 진행합니다.
```

### 6-3. 맛집 검색 결과가 0건인 경우

```
Kakao API에서 검색 결과가 없는 경우에도 프로그램은 중단되지 않습니다.

- 검색 결과 0건 → 다음 단계로 진행

맛집 목록은 빈 리스트로 처리되며 최종 리포트에서는 맛집 데이터가 없는 것으로 표시됩니다.
```

### 6-4. LLM JSON 파싱 실패

```
1차 여행지 추천 과정에서 LLM의 응답을 JSON으로 정상적으로 처리하지 못하면 최대 1회 재시도합니다.

즉, 총 최대 2번까지 LLM 호출을 시도합니다.

⚠️ 추천 결과 형식 오류 (시도 1/2)

두 번째 시도에서도 정상적인 JSON을 받지 못하면 오류를 발생시키고 프로그램을 종료합니다.

무한 재시도는 하지 않습니다.
```

### 6-5. 오류 기록 방식

> 💡 *발생한 오류들이 결과 JSON의 errors 배열에 기록된다는 것을 설명하세요.*
> 

```
프로그램 실행 중 발생하는 일부 오류는 errors 리스트에 저장됩니다.

최종적으로 저장되는 JSON 파일에는 다음과 같이 오류 목록이 포함됩니다.

{
  "errors": [
    "맛집 API HTTP 오류 (401)"
  ]
}

오류가 발생하지 않았다면 다음과 같이 빈 배열로 저장됩니다.

{
  "errors": []
}
```

---

## 7. 보안 주의사항 ⚠️

### 7-1. API 키를 절대 코드에 직접 쓰지 않는 이유

```
1. 협업 및 Git 저장소 사용 시 API 키가 외부에 유출되는 것을 방지할 수 있습니다.
2. API 키를 변경하거나 교체할 때 프로그램 코드를 수정하지 않아도 됩니다.
3. API 키가 외부에 공개되어 다른 사람이 무단으로 사용하는 경우 발생할 수 있는 과금 및 보안 사고를 예방할 수 있습니다.
```

현재 프로그램은 다음과 같이 `os.getenv()`를 사용하여 API 키를 불러옵니다.

```
os.getenv("GEMINI_API_KEY")
os.getenv("KAKAO_API_KEY")
```

따라서 API 키를 Python 코드에 직접 작성하지 않습니다.

---

## 8. 프로젝트 파일 구조

```

`travel-project/
│
├── travel_planner.py
├── .env
├── .env.example
├── .gitignore
├── README.md
│
└── results/
    ├── YYYY-MM-DD_data.json
    └── YYYY-MM-DD_travel_plan.md`
각 파일의 역할은 다음과 같습니다.

`travel_planner.py
→ 여행 추천 프로그램의 Python 코드

.env
→ 실제 API 키를 저장하는 환경설정 파일
→ Git에 업로드하지 않음

.env.example
→ 필요한 환경변수의 이름과 형식을 보여주는 예시 파일
→ 실제 API 키는 포함하지 않음

.gitignore
→ Git에 업로드하지 않을 파일을 지정

README.md
→ 프로그램의 사용 방법 및 실행 환경 설명

results/
→ 프로그램 실행 후 생성되는 JSON 및 Markdown 결과 파일 저장 폴더`
`.env.example`의 예시는 다음과 같이 작성할 수 있습니다.

`GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
KAKAO_API_KEY=YOUR_KAKAO_API_KEY_HERE`
```
