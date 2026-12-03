import os
import re
import time

from datetime import datetime
from bs4 import BeautifulSoup
from robot.libraries.BuiltIn import BuiltIn

timestamp = datetime.now().strftime("%Y%m%d")
screenshot_root = os.path.join(os.getcwd(), f"{timestamp}_screenshot")

def ensure_folder(path):
    if not os.path.exists(path):
        os.makedirs(path)
        

def search_data_from_html(page, html, target_item):
    soup = BeautifulSoup(html, "html.parser")
    step_list = soup.find("div", class_="step-list")
    get_mobile_name = re.search(r"mobile_name:\s*(\S+)", page.locator("#step-right").inner_text())
    if get_mobile_name:
        mobile_name = get_mobile_name.group(1)
        # print(f"mobile_name = {mobile_name}")

    ping_counter = 0        #紀錄處理第幾個[log]Ping Test
    for step in step_list:
        index = step.get("index")
        text = step.text.strip()
        # print(f"index: {index}, 內容: {text}")
        if '[log]Ip Address' in text:
            # assert_and_screenshot(page, index, text, 'inet 10.0.0.', mobile_name, target_item)
            screenshot(page, index, text, 'inet 10.0.0.', mobile_name, target_item)

        # else:
        #     raise AssertionError(f"❌ Report 找不到 '[log]Ip Address' ！")
    
        if '[log]SSID' in text:
            # assert_and_screenshot(page, index, text, 'SSID: ', mobile_name, target_item)
            screenshot(page, index, text, 'SSID: ', mobile_name, target_item)
        # else:
        #     raise AssertionError(f"❌ Report 找不到 '[log]SSID' ！")
        
        if '[log]Ping Test' in text:
            if ping_counter == 0:
                # assert_and_screenshot(page, index, text, 'PING 8.8.8.8 (8.8.8.8)', mobile_name, target_item)
                screenshot(page, index, text, 'PING 8.8.8.8 (8.8.8.8)', mobile_name, target_item)
            elif ping_counter == 1:
                # assert_and_screenshot(page, index, text, 'PING www.google.com', mobile_name, target_item)
                screenshot(page, index, text, 'PING www.google.com', mobile_name, target_item)
            ping_counter += 1
        # elif 'AdbShellError' in text:
        #     screenshot(page, index, text, 'PING 8.8.8.8 (8.8.8.8) or PING www.google.com', mobile_name, target_item)
        # else:
        #     raise AssertionError(f"❌ Report 找不到 '[log]Ping Test' ！")

            # print(f"-"*32)

def screenshot(page, index, text, keyword, mobile_name, target_item):
    page.locator('div.step[index="'+str(index)+'"]').click()
    ping_test_2 = page.locator("#step-right")
    if keyword in ping_test_2.inner_text():
        ensure_folder(screenshot_root)
        # folder = re.match(r"^(#\s*\d+\[log\].*?)(\d+s\s+\d+ms)?$", text)
        folder = None
        if keyword == 'PING 8.8.8.8 (8.8.8.8)':
            folder_name = '[log]Ping Test_1'

        elif keyword == 'PING www.google.com':
            folder_name = '[log]Ping Test_2'

        else:
            folder = re.search(r"\[log\][A-Za-z ]+", text)
            if folder:
                folder_name = folder.group(0).strip()
                
        folder_path = os.path.join(screenshot_root, folder_name)
        ensure_folder(folder_path)
        page.screenshot(path=f"{folder_path}/{target_item}/{mobile_name}.png")
        print(f"處理 {mobile_name} index={index} {target_item} → {folder_name}")
    
        return True

    else:
        # print(f"❌ 關鍵字「{keyword}」未出現在 {text}！")
        BuiltIn().fail(f"❌ 關鍵字「{keyword}」未出現在 {text}！")

def assert_and_screenshot(page, index, text, keyword, mobile_name, target_item):
    page.locator('div.step[index="'+str(index)+'"]').click()
    ping_test_2 = page.locator("#step-right")
    if keyword not in ping_test_2.inner_text():
        raise AssertionError(f"❌ 關鍵字「{keyword}」未出現在 {text}！")
    screenshot(page, index, text, keyword, mobile_name, target_item)
    


# if __name__ == "__main__":
#     extract_data_from_html()