import os
import re
import time

from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
from data_processing import mobile_excel

from find_html import find_html_files  
from search_data import search_data_from_html
from collect_run_artifacts import move_all_to_batch_folder

timestamp = datetime.now().strftime("%Y%m%d")
screenshot_root = os.path.join(os.getcwd(), f"{timestamp}_screenshot")

def extract_data_from_html(target_item, target_mobile):
    for item, path_list in find_html_files().items():
        if item and item == target_item:
            for mobile, path in path_list.items():
                if target_mobile and mobile != target_mobile:
                    continue
                convert_web_page(mobile, str(path), target_item)
        
    # mobile_excel()
    generated_files = [
        Path("output.xlsx"),   # 若有產出 Excel 或報表，可一併收進同一個批次資料夾
    ]
    # 跑完後把時間戳資料夾、截圖資料夾與報表全部丟進 batch_runs/YYYYMMDD_HHMMSS/
    move_all_to_batch_folder(
        source_dir=".",
        batch_root="batch_runs",
        extra_paths=generated_files,
        keep_names={"results"},  # 若有不想被搬走的資料夾可放這裡
    )

def convert_web_page(mobile, file_path, target_item):
    html_path = os.path.abspath(file_path)
    url = "file://" + html_path  

    with sync_playwright() as p:
        # browser = p.chromium.launch(headless=False) 
        browser = p.chromium.launch()   # Playwright 預設本來就是 headless=True  
        page = browser.new_page()
        page.goto(url)
        page.wait_for_timeout(3000)
        html = page.content()
        search_data_from_html(page, html, target_item)

if __name__ == "__main__":
    extract_data_from_html()