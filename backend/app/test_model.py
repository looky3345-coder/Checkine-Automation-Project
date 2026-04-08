import google.generativeai as genai

# 💡 main.py에 넣으셨던 진짜 API 키를 여기에 넣어주세요.
GEMINI_API_KEY = "AIzaSyA8pwd_frX0BpueSfdl34fCMr1jB3_7plE"
genai.configure(api_key=GEMINI_API_KEY)

print("✨ 현재 API 키로 사용 가능한 텍스트 생성 모델 목록 ✨")
for m in genai.list_models():
    # 텍스트를 생성할 수 있는(generateContent) 모델만 걸러서 출력합니다.
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)