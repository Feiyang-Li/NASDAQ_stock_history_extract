# NASDAQ extractor

## purpose
I needed a reliable way to obtain long-horizon historical stock data for quantitative analysis, CFA learning, and finance projects. Public APIs often have rate limits, format differences, or missing fields. NASDAQ's own website offers clean CSV downloads per symbol, but doing it manually for hundreds or thousands of stocks is not practical. This project automates that manual process.

## Main structure:
main.py: The main orchestration script. It reads the NASDAQ symbol list, creates multiple Chrome drivers, manages batched concurrent downloads, and moves finished CSV files into a clean storage folder.
util.py: Small utility module to load CSV/Excel files and support consistent file input for future extensions.
packetReplace.py: A mitmproxy addon that replaces a specific JavaScript resource from nasdaq.com with a local version. This is prepared for future cases where the site might use obfuscated or anti-bot JS that needs to be overridden.
mitmSubProcess.py: A placeholder for managing mitmproxy as a subprocess so the scraper can be run behind a transparent proxy if needed.
nasdaqLst.csv: The input universe of NASDAQ symbols used to drive the batch download.

## Tech it used:
    Python
    Selenium
    ChromeDriver
    pandas
    concurrent.futures
    mitmproxy
    CSV


## how to start?

1. pip install -r requirement.txt
2. python main.py

## potential problem
1. slow internet speed causing download failure
2. Change of Xpath on Nasdaq website, need manually change it.



