import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
import random

df = pd.read_csv("ratings.csv", encoding="utf-8-sig", sep=";")
service = Service("D:\\kinoparse\\chromedriver.exe")
options = webdriver.ChromeOptions()
driver = webdriver.Chrome(service=service, options=options)

def login_imdb():
     driver.get("https://www.imdb.com")
     time.sleep(4)
     WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Sign In']"))).click()
     time.sleep(2)
     WebDriverWait(driver, 30).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Sign in with IMDb']"))).click()
     time.sleep(11)
login_imdb()
input("👤 После входа в аккаунт нажми Enter...")

for i, row in df.iterrows():
    title = str(row['title'])
    year = str(row['year'])
    rating = int(row['rating'])

    search_query = f"{title} {year}"
    print(f"🔎 {i+1}. Ищу: {search_query} — Оценка: {rating}")

    driver.get("https://www.imdb.com")
    time.sleep(1)

    search_input = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.ID, "suggestion-search"))
        )
    search_input.clear()
    search_input.send_keys(search_query)
    time.sleep(1.5)
    first_suggestion = WebDriverWait(driver, 10).until(
         EC.presence_of_element_located((By.CSS_SELECTOR, "ul.react-autosuggest__suggestions-list li a"))
        )
    first_suggestion.click()
    time.sleep(1)

    try:
        WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Rate')]"))
        ).click()
        time.sleep(1)
        popup_star = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, f"//div[contains(@class, 'ipc-starbar__rating')]/button[@aria-label='Rate {rating}']"))
            )
        driver.execute_script("arguments[0].click();", popup_star)
        time.sleep(1)
        WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.ipc-rating-prompt__rate-button"))).click()
        print(f"⭐ Установлена оценка: {rating}")
        time.sleep(random.uniform(2, 4))
    except Exception as e:
        print(f"❌ Не удалось поставить оценку для: {search_query}")
        continue   
print("✅ Все оценки обработаны.")
driver.quit()