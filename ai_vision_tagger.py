import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# .env 파일에 선언된 OpenAI API Key를 불러옵니다.
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

def extract_attributes_from_image(image_url, product_name):
    """
    OpenAI GPT-4o (Vision) 모델을 활용하여 
    제품 이미지 URL로부터 핵심 색상과 스타일을 분석합니다.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "당신은 현대백화점의 전문 패션 AI 어시스턴트입니다. 주어진 상품의 이름과 이미지를 보고, 대표 색상(Color)과 스타일(Style)을 추출해 주세요. 결과는 반드시 아래와 같은 포맷의 순수 JSON으로만 반환해야 합니다.\n\n{\"primary_color\": \"블랙\", \"style\": \"스포티\"}"
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"상품명: {product_name}"},
                        {"type": "image_url", "image_url": {"url": image_url}}
                    ]
                }
            ],
            max_tokens=300
        )
        result_text = response.choices[0].message.content
        
        # Markdown 백틱(```json)이 포함된 경우 제거
        if result_text.startswith("```json"):
            result_text = result_text[7:-3].strip()
            
        attributes = json.loads(result_text)
        return attributes
    except Exception as e:
        print(f"[!] AI 비전 분석 에러: {e}")
        return {"primary_color": "확인 불가", "style": "확인 불가"}

def process_crawled_data(input_file='hmall_sample_data.json', output_file='hmall_ai_tagged_data.json'):
    print(f"[*] AI Vision 멀티모달 태깅 파이프라인 시작 (입력: {input_file})")
    
    if not api_key or api_key == "여기에_OPENAI_API_KEY를_입력하세요":
         print("[!] 에러: OPENAI_API_KEY가 설정되지 않았습니다. crawler/.env 파일을 열고 API 키를 입력해 주세요.")
         return
         
    with open(input_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
        
    print(f"[*] 추출된 {len(products)}개의 상품 이미지를 AI가 분석합니다...")
    
    for idx, item in enumerate(products):
        print(f"[{idx+1}/{len(products)}] 분석 중: {item['name']} ...")
        img_url = item.get('image_url')
        if img_url and str(img_url).startswith('http'):
            # 실제 GPT-4o API 호출부
            ai_tags = extract_attributes_from_image(img_url, item['name'])
            item['ai_attributes'] = ai_tags
            print(f"  -> ✨ 추출 결과: 색상({ai_tags.get('primary_color')}) / 스타일({ai_tags.get('style')})")
        else:
            item['ai_attributes'] = {"primary_color": "확인 불가", "style": "확인 불가"}
            
    # 최종 결과 저장
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
        
    print(f"\n[*] 완벽합니다! AI 태깅 결과가 '{output_file}'에 저장되었습니다.")

if __name__ == "__main__":
    process_crawled_data()
