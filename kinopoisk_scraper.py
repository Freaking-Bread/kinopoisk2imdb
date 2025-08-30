import time
import pandas as pd
import re   
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def transliterate(text):
    ru_to_lat = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g',
        'д': 'd', 'е': 'e', 'ё': 'e', 'ж': 'zh',
        'з': 'z', 'и': 'i', 'й': 'i', 'к': 'k',
        'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o',
        'п': 'p', 'р': 'r', 'с': 's', 'т': 't',
        'у': 'u', 'ф': 'f', 'х': 'kh', 'ц': 'ts',
        'ч': 'ch', 'ш': 'sh', 'щ': 'shch', 'ы': 'y',
        'э': 'e', 'ю': 'yu', 'я': 'ya', 'ь': '', 'ъ': ''
    }
    return ''.join(ru_to_lat.get(c.lower(), c) for c in text)

service = Service("D:\\kinoparse\\chromedriver.exe")
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=service, options=options)

def login_kinopoisk():
    driver.get("https://www.kinopoisk.ru/")
    time.sleep(20)
    login_button = driver.find_element(By.XPATH, "//button[contains(., 'Войти')]").click()
    time.sleep(8)

def wait_for_ratings(timeout=30):
    print("⏳ Ждём появления оценок...")
    WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.item"))
    )
    print("✅ Таблица с оценками найдена.")

def get_ratings():
    driver.get("https://www.kinopoisk.ru/user/165622716/votes/list/vs/vote/page/1/#list")
    wait_for_ratings() 
    films = []
    page = 1
    while True:
        print(f"Обрабатываю страницу {page}...")
        rows = driver.find_elements(By.CSS_SELECTOR, "div.item")
        print("Найдено строк:", len(rows))
        for row in rows:
            try:
                title_rus = row.find_element(By.CSS_SELECTOR, ".nameRus").text.strip()
                try:
                    title_eng_raw = row.find_element(By.CSS_SELECTOR, ".nameEng").text.strip()
                    if title_eng_raw:
                        title_eng = title_eng_raw
                    else:
                        title_rus_clean = re.sub(r'\s*\(.*?\)', '', title_rus).strip()
                        title_eng = transliterate(title_rus_clean)
                except:
                    print("⚠️ Элемент nameEng не найден, использован транслит")
                    title_rus_clean = re.sub(r'\s*\(.*?\)', '', title_rus).strip()
                    title_eng = transliterate(title_rus_clean)
                year_match = re.search(r'\b(19|20)\d{2}\b', title_rus)
                year = year_match.group(0) if year_match else ''
                my_score = row.find_element(By.CSS_SELECTOR, "div.myVote").text.strip()
                films.append({
                    "title": title_eng,
                    "year": year,
                    "rating": my_score
                })
            except Exception as e:
                print("⚠️ Ошибка при обработке строки", e)  
                continue
        page += 1
        try:
            pagination = driver.find_element(By.XPATH, f"//a[contains(@href, '/page/{page}/')]")
            driver.execute_script("arguments[0].click();", pagination)
            time.sleep(0.5)
            print(f"➡️ Переход на страницу {page}...")
            WebDriverWait(driver, 10).until(lambda d: f"/page/{page}/" in d.current_url or f"page/{page}/" in d.page_source)    
            wait_for_ratings()
        except Exception as e:
            print("🚫 Больше страниц нет или ошибка перехода:", e)
            break

    df = pd.DataFrame(films)
    df.to_csv("ratings.csv", index=False, encoding="utf-8-sig", sep=";")
    print("✅ Сохранено фильмов:", len(df), "оценок")
try:
    login_kinopoisk()
    input("👤 После входа в аккаунт нажми Enter...")
    get_ratings()
finally:
    driver.quit()