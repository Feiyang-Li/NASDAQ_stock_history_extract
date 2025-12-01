import os
import util
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from mitmproxy import http
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import subprocess
import time
import shutil
import pandas as pd





class dataSnacher:
    def __init__(self, storeLoc = "./stockInfo", timeOut = 5):
        # mit subprocess initiate
        self.storeLoc = storeLoc
        os.makedirs(self.storeLoc + "/.temp", exist_ok=True)
        self.downloadPath = os.path.abspath(self.storeLoc + "/.temp")
        self.storeTo = os.path.abspath(self.storeLoc)
        self.downloadScript = """ 
        window.downloaders[0].downloadGeneral();
        """
        self.timeOut = timeOut
        self.mitm = subprocess.Popen([
            "mitmproxy", 
            "--mode", "regular@8082",
            "-s", "packetReplace.py" 
        ])
        print("Mitmproxy started")

        self.failLog = []



    def driverSetUp(self):
        options = Options()
        options.add_argument("--start-maximized") 
        options.add_argument('--proxy-server=http://127.0.0.1:8082')
        options.add_experimental_option("prefs", {
            "download.default_directory": self.downloadPath,  # Set download location
            "download.prompt_for_download": False,       # No "Save as" dialog
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,                 # Prevents blocking downloads
            "profile.default_content_setting_values.automatic_downloads": 1
        })
        # options.add_argument("--headless=new")
        self.driver = webdriver.Chrome(options=options)


    def getStockExcel(self, stockAbb: str):
        requestUrl = "https://www.nasdaq.com/market-activity/stocks/" + stockAbb + "/historical?page=1&rows_per_page=10&timeline=y10"
        self.driver.get(requestUrl)
        WebDriverWait(self.driver, 10).until(
            lambda f: f.execute_script("return typeof window.downloaders !== 'undefined';")
        )
        self.driver.execute_script(self.downloadScript)
        files = os.listdir(self.downloadPath)
        if files:
        #     if len(files) > 1:
        #         self.failLog.append(stockAbb + "-1")
            shutil.move( os.path.join(self.downloadPath, files[-1]), os.path.join(self.storeLoc, stockAbb + ".csv"))
        else:
            self.failLog.append(stockAbb)
        time.sleep(self.timeOut)
        return self.failLog


    def __del__(self):
        self.mitm.terminate()
        print("mitm done")

ds = dataSnacher(timeOut=2)
## list of stocks
nasdf = pd.read_csv("./input/nasdaqLst.csv")
nasLst = nasdf["Symbol"].tolist()
funcFail = []
ds.driverSetUp()
for abb in nasLst:
    try: 
        ds.getStockExcel(abb)
    except:
        funcFail.append(abb)
        print(f'{abb} not able to get')

failLog = ds.failLog
failLogTot = failLog + funcFail
with open("failLog.txt", "w") as f:
    for fail in failLogTot:
        f.write(str(fail) + "\n")
