import pandas as pd
import concurrent.futures
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from mitmproxy import http
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import os
import time
import shutil

nasdf = pd.read_csv("./input/nasdaqLst.csv")
nasLst = nasdf["Symbol"].tolist()
funcFail = []

BATCH_SIZE = 5
BATCH_DELAY = 10  # seconds between batches
MAX_WORKERS = 5   # Number of threads to use concurrently
storeLoc = "./stockInfo"
os.makedirs(storeLoc + "/.temp", exist_ok=True)
downloadPath = os.path.abspath(storeLoc + "/.temp")
storeTo = os.path.abspath(storeLoc)
timeOut = 5
failLog = []

def driverInitialization():
    drivers = []
    options = Options()
    #options.add_argument("--headless=new")
    options.add_argument("--start-maximized") 
    options.add_experimental_option("prefs", {
        "download.default_directory": downloadPath,  # Set download location
        "download.prompt_for_download": False,       # No "Save as" dialog
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,                 # Prevents blocking downloads
        "profile.default_content_setting_values.automatic_downloads": 1
    })
    for i in range(BATCH_SIZE):
        drivers.append(webdriver.Chrome(options=options))
    return drivers

def driverTermination(drivers):
    for i in range(BATCH_SIZE):
        drivers[i].close()


def getStockInfo(stockAbb, driver):
    requestUrl = "https://www.nasdaq.com/market-activity/stocks/" + stockAbb + "/historical?page=1&rows_per_page=10&timeline=y10"
    driver.get(requestUrl)
    downloadBut = driver.find_element(By.XPATH, "/html/body/div[2]/div/main/div[2]/article/div/div[2]/div/div[2]/div[1]/div[1]/div[3]/div/div[1]/div[1]/div[2]/button")
    downloadBut.click()
    files = os.listdir(downloadPath)
    if files:
    #     if len(files) > 1:
    #         failLog.append(stockAbb + "-1")
        shutil.move( os.path.join(downloadPath, files[-1]), os.path.join(storeLoc, stockAbb + ".csv"))
    else:
        failLog.append(stockAbb)
    time.sleep(timeOut)

        
def download_wrapper(stockAbb, driver):
    try:
        getStockInfo(stockAbb, driver)
        print(f"{stockAbb} done")
    except Exception as e:
        print(f"{stockAbb} failed: {e}")
        return stockAbb
    return None

def batched_download(stock_list):
    fail_log = []
    drivers = driverInitialization()
    time.sleep(BATCH_SIZE)
    for i in range(0, len(stock_list), BATCH_SIZE):
        batch = stock_list[i:i+BATCH_SIZE]
        print(f"Processing batch {i//BATCH_SIZE + 1} with {len(batch)} stocks...")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(download_wrapper, batch, drivers))
            # Filter out failed
            batch_fails = [r for r in results if r is not None]
            fail_log.extend(batch_fails)
        
        print(f"Waiting {BATCH_DELAY} seconds before next batch...")
        time.sleep(BATCH_DELAY)
    driverTermination(drivers)
    return fail_log

# Example usage:
nasdf = pd.read_csv("./input/nasdaqLst.csv")
nasLst = nasdf["Symbol"].tolist()
failLogTot = batched_download(nasLst)

# Save final fail log
with open("failLog.txt", "w") as f:
    for fail in failLogTot:
        f.write(fail + "\n")