import time
import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd

def crawl_hmall(keyword="바람막이", max_items=10):
    print(f"[*] Hmall 실시간 검색 크롤링 시작: '{keyword}' (최대 {max_items}개)")
    
    # Headless 설정
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    )
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    products = []
    
    try:
        # 서브에이전트가 탐색한 정확한 Hmall 검색 URL
        search_url = f"https://www.hmall.com/md/pde/search?searchTerm={keyword}"
        driver.get(search_url)
        
        print("[*] 페이지 로딩 대기 중 (5초)...")
        time.sleep(5) 
        
        # 스크롤 동작 (전체 상품군 로드)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight/3);")
        time.sleep(2)
        
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        
        # 정확한 상품 래퍼 클래스
        product_elements = soup.select('figure.pdthumb')
        
        if not product_elements:
            print("[!] 상품을 찾을 수 없습니다. (HTML 구조 렌더링 실패)")
            
        for idx, item in enumerate(product_elements[:max_items]):
            try:
                # 상품명 영역 추출
                name_tag = item.select_one('figcaption div, figcaption .title')
                full_name = name_tag.text.strip() if name_tag else "이름 정보 없음"
                
                # 정규식 패턴으로 [브랜드명] 분리 추출
                brand = "없음"
                name = full_name
                brand_match = re.search(r'\[(.*?)\]\s*(.*)', full_name)
                if brand_match:
                    brand = brand_match.group(1).strip()
                    name = brand_match.group(2).strip()
                
                # 가격 추출 (할인가 기준)
                price_tag = item.select_one('ins em')
                if not price_tag:
                    price_tag = item.select_one('del em') # 할인가 없으면 원가
                price = price_tag.text.strip() if price_tag else "0"
                
                # 이미지 URL 추출
                img_tag = item.select_one('img')
                image_url = img_tag['src'] if img_tag else ""
                
                # 리스트의 상세 페이지 링크 추출
                link_tag = item.select_one('a')
                product_url = "https://www.hmall.com" + link_tag['href'] if link_tag and 'href' in link_tag.attrs else ""
                
                if name != "이름 정보 없음":
                    products.append({
                        "id": f"H_{idx+1}",
                        "brand": brand,
                        "name": name,
                        "price": price,
                        "image_url": image_url,
                        "product_url": product_url,
                        "tags": [keyword]
                    })
            except Exception as e:
                continue
                
    finally:
        driver.quit()
        
    print(f"[*] 총 {len(products)}개 상품 데이터 수집 완료!")
    
    if products:
        output_file = 'hmall_sample_data.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)
        print(f"[*] '{output_file}' 파일에 결과 저장됨.")
        
        df = pd.DataFrame(products)
        print("\n--- 파싱된 데이터 요약 ---")
        print(df[['brand', 'name', 'price']])
    
    return products

if __name__ == "__main__":
    crawl_hmall("바람막이", max_items=10)
