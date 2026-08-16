# travel_planner.py

import argparse
import json
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # .env 파일 읽기

# ─────────────────────────────────────
# 0. API 키 확인
# ─────────────────────────────────────
def check_api_keys():
    required_keys = ["GEMINI_API_KEY", "KAKAO_API_KEY"]
    for key in required_keys:
        if not os.getenv(key):
            print(f"❌ 오류: {key}가 설정되지 않았습니다.")
            print("👉 .env 파일에 키를 추가하거나 환경변수를 설정하세요.")
            sys.exit(1)
    print("✅ API 키 확인 완료")

# ─────────────────────────────────────
# 1. CLI 인터페이스
# ─────────────────────────────────────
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

# ─────────────────────────────────────
# 2. LLM 1차 추천
# ─────────────────────────────────────
def get_travel_recommendation(date: str) -> dict:
    import openai
    client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

    prompt = f"""
    여행 날짜: {date}
    이 시기에 국내 여행하기 좋은 도시를 1곳 추천해주세요.
    현재 날씨와 실제 행사 개최 여부를 직접 조회할 수 없으므로,
    확인되지 않은 날씨 수치나 행사명/일정을 사실처럼 단정하지 마세요.
    반드시 아래 JSON 형식으로만 응답하세요. 다른 텍스트는 포함하지 마세요.

    {{
        "recommended_city": "도시명",
        "weather": "계절 기준 예상 날씨 요약 또는 확인 필요",
        "events": ["확인 필요"],
        "reason": "추천 이유"
    }}
    """

    for attempt in range(2):  # 최대 2번 시도 (재시도 1회)
        try:
            response = client.chat.completions.create(
                 model="gemini-3.6-flash",
                 messages=[{"role": "user", "content": prompt}],
                 response_format={"type": "json_object"}  # JSON 강제
            )
            result = json.loads(response.choices[0].message.content)

            required_fields = {"recommended_city", "weather", "events", "reason"}
            missing = required_fields - result.keys()
            if missing:
                raise ValueError(f"필수 필드 누락: {', '.join(sorted(missing))}")

            if not isinstance(result["events"], list):
                raise ValueError("events는 리스트여야 합니다.")

            return result

        except (json.JSONDecodeError, ValueError) as e:
            print(f"  ⚠️ 추천 결과 형식 오류 (시도 {attempt+1}/2): {e}")
            if attempt == 1:
                raise RuntimeError("LLM 추천 결과를 정상적인 JSON 형식으로 받지 못했습니다.") from e
        except Exception as e:
            if attempt == 1:
                raise RuntimeError(f"LLM 추천 생성 실패: {e}") from e
            print(f"  ⚠️ LLM 호출 실패 (시도 {attempt+1}/2): {e}")

# ─────────────────────────────────────
# 3. 맛집 검색
# ─────────────────────────────────────
def search_restaurants(city: str, errors: list) -> list:
    import requests

    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {os.getenv('KAKAO_API_KEY')}"}
    params = {"query": f"{city} 맛집", "size": 5}

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()

        places = response.json().get("documents", [])

        if not places:
            print("  - 검색 결과 0건 → 다음 단계로 진행")
            errors.append(f"{city} 맛집 검색 결과가 없습니다.")
            return []

        return [{
            "name": p.get("place_name"),
            "address": p.get("address_name"),
            "category": p.get("category_name"),
            "url": p.get("place_url"),
            "x": p.get("x"),
            "y": p.get("y")
        } for p in places]

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response is not None else "알 수 없음"
        message = f"맛집 API HTTP 오류 ({status_code})"
        print(f"  - ❌ {message}. 키 설정을 확인하세요.")
        print("  - 맛집 섹션은 '데이터 없음'으로 처리하고 계속 진행합니다.")
        errors.append(message)
        return []
    except requests.exceptions.RequestException as e:
        message = f"맛집 API 요청 오류: {e}"
        print(f"  - ❌ {message}")
        errors.append(message)
        return []
    except (ValueError, KeyError) as e:
        message = f"맛집 API 응답 처리 오류: {e}"
        print(f"  - ❌ {message}")
        errors.append(message)
        return []

# ─────────────────────────────────────
# 4. 최종 리포트 생성
# ─────────────────────────────────────
def generate_report(recommendation: dict, restaurants: list, errors: list) -> str:
    import openai
    client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

    restaurant_text = "\n".join([
        f"- {r['name']} ({r['address']})" for r in restaurants
    ]) if restaurants else "- 데이터 없음"

    error_text = "\n".join(f"- {e}" for e in errors) if errors else "- 없음"

    prompt = f"""
    아래 정보를 바탕으로 여행 리포트를 Markdown 형식으로 작성해주세요.
    입력된 데이터에 없는 사실을 새로 만들어내지 마세요.
    특히 날씨와 행사 정보가 '확인 필요'라면 그렇게 표시하세요.

    추천 도시: {recommendation.get('recommended_city')}
    날씨: {recommendation.get('weather')}
    행사: {recommendation.get('events')}
    추천 이유: {recommendation.get('reason')}
    맛집 목록:
    {restaurant_text}
    오류 목록:
    {error_text}

    아래 섹션을 반드시 포함하세요:
    # 국내 여행 추천 리포트
    ## 추천 지역
    ## 추천 이유
    ## 날씨 요약
    ## 행사/축제
    ## 맛집 추천
    ## 1일 일정 제안
    ## 오류 요약
    """

    try:
        response = client.chat.completions.create(
            model="gemini-3.6-flash",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        errors.append(f"리포트 생성 실패: {e}")
        print(f"  - ❌ 리포트 생성 실패: {e}")
        print(f"  - 오류 타입: {type(e).__name__}")
        print("  - 기본 리포트로 저장합니다.")

        event_text = ", ".join(recommendation.get("events", []))
        restaurant_lines = restaurant_text
        return f"""# 국내 여행 추천 리포트

## 추천 지역
{recommendation.get("recommended_city", "데이터 없음")}

## 추천 이유
{recommendation.get("reason", "데이터 없음")}

## 날씨 요약
{recommendation.get("weather", "확인 필요")}

## 행사/축제
{event_text or "확인 필요"}

## 맛집 추천
{restaurant_lines}

## 1일 일정 제안
추천 지역의 주요 관광지를 중심으로 오전·오후·저녁 일정을 구성하세요.

## 오류 요약
{error_text}
"""

# ─────────────────────────────────────
# 5. 결과 저장
# ─────────────────────────────────────
def save_results(date, recommendation, restaurants, report, errors):
    os.makedirs("results", exist_ok=True)

    # JSON 저장
    json_data = {
        "recommendation": recommendation,
        "restaurants": restaurants,
        "errors": errors
    }
    json_path = f"results/{date}_data.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)

    # Markdown 저장
    md_path = f"results/{date}_travel_plan.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"  - JSON 저장: {json_path}")
    print(f"  - 리포트 저장: {md_path}")

# ─────────────────────────────────────
# 메인 실행 흐름
# ─────────────────────────────────────
def main():
    check_api_keys()
    args = parse_args()
    errors = []  # 오류 목록 (빈 리스트로 시작)

    print("[1/3] 1차 추천 생성 중(LLM)...")
    recommendation = get_travel_recommendation(args.date)

    print("[2/3] 맛집 검색 중(지도/장소 API)...")
    restaurants = search_restaurants(recommendation["recommended_city"], errors)

    print("[3/3] 최종 리포트 생성 중(LLM)...")
    report = generate_report(recommendation, restaurants, errors)

    save_results(args.date, recommendation, restaurants, report, errors)
    print(f"\n완료! results/{args.date}_travel_plan.md 를 확인하세요.")

if __name__ == "__main__":
    main()

    