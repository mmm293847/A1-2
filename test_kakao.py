import requests
import os
from dotenv import load_dotenv

print("=== Kakao API 테스트 시작 ===")

load_dotenv()

api_key = os.getenv("KAKAO_API_KEY")

print("API 키 존재:", bool(api_key))

url = "https://dapi.kakao.com/v2/local/search/address.json"

headers = {
    "Authorization": f"KakaoAK {api_key}"
}

params = {
    "query": "전북 삼성동 100"
}

print("Kakao API 요청 중...")

response = requests.get(
    url,
    headers=headers,
    params=params
)

print("상태 코드:", response.status_code)
print("응답:")
print(response.text)

print("=== 테스트 종료 ===")