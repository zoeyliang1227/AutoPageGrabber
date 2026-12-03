import os
import re
from datetime import datetime
from bs4 import BeautifulSoup
from robot.libraries.BuiltIn import BuiltIn

timestamp = datetime.now().strftime("%Y%m%d")
screenshot_root = os.path.join(os.getcwd(), f"{timestamp}_screenshot")
EXPECTED_PING_COUNT = 2  # 預期每個裝置應有的 [log]Ping Test 數量，若不同可自行調整


def ensure_folder(path):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def search_data_from_html(page, html, target_item):
    soup = BeautifulSoup(html, "html.parser")
    step_list = soup.select("div.step-list > div.step")
    if not step_list:
        BuiltIn().fail("❌ Report 中找不到任何 div.step-list > div.step 步驟！")

    step_right_text = page.locator("#step-right").inner_text()
    get_mobile_name = re.search(r"mobile_name:\s*(\S+)", step_right_text)
    if not get_mobile_name:
        BuiltIn().fail("❌ 無法從 #step-right 取得 mobile_name！")
    mobile_name = get_mobile_name.group(1)

    ip_found = False
    ssid_found = False
    ping_counter = 0  # 紀錄處理第幾個 [log]Ping Test

    for step in step_list:
        index = step.get("index")
        if index is None:
            continue
        text = step.get_text(strip=True)

        if "[log]Ip Address" in text:
            ip_found = True
            screenshot(page, index, text, "inet 10.0.0.", mobile_name, target_item)

        if "[log]SSID" in text:
            ssid_found = True
            screenshot(page, index, text, "SSID: ", mobile_name, target_item)

        if "[log]Ping Test" in text:
            if ping_counter == 0:
                screenshot(page, index, text, "PING 8.8.8.8 (8.8.8.8)", mobile_name, target_item)
            elif ping_counter == 1:
                screenshot(page, index, text, "PING www.google.com", mobile_name, target_item)
            else:
                BuiltIn().fail(f"❌ {mobile_name} 出現超出預期的 [log]Ping Test（第 {ping_counter + 1} 個），index={index}")
            ping_counter += 1

    # 迴圈結束後檢查是否完整執行
    missing_items = []
    if not ip_found:
        missing_items.append("[log]Ip Address")
    if not ssid_found:
        missing_items.append("[log]SSID")
    if ping_counter < EXPECTED_PING_COUNT:
        missing_items.append(f"[log]Ping Test（實際 {ping_counter} / 預期 {EXPECTED_PING_COUNT}）")

    if missing_items:
        BuiltIn().fail(
            f"❌ {mobile_name}（{target_item}）步驟未跑完整，缺少：{', '.join(missing_items)}"
        )


def screenshot(page, index, text, keyword, mobile_name, target_item):
    page.locator(f'div.step[index="{index}"]').click()
    step_right = page.locator("#step-right")
    if keyword in step_right.inner_text():
        if keyword == "PING 8.8.8.8 (8.8.8.8)":
            folder_name = "[log]Ping Test_1"
        elif keyword == "PING www.google.com":
            folder_name = "[log]Ping Test_2"
        else:
            folder = re.search(r"\[log\][A-Za-z ]+", text)
            if not folder:
                BuiltIn().fail(f"❌ 無法從步驟文字解析資料夾名稱：{text}")
            folder_name = folder.group(0).strip()

        save_dir = os.path.join(screenshot_root, folder_name, str(target_item))
        ensure_folder(save_dir)
        save_path = os.path.join(save_dir, f"{mobile_name}.png")
        page.screenshot(path=save_path)
        print(f"處理 {mobile_name} index={index} {target_item} → {folder_name}")
        return True

    BuiltIn().fail(f"❌ 關鍵字「{keyword}」未出現在 {text}！")


def assert_and_screenshot(page, index, text, keyword, mobile_name, target_item):
    page.locator(f'div.step[index="{index}"]').click()
    step_right = page.locator("#step-right")
    if keyword not in step_right.inner_text():
        BuiltIn().fail(f"❌ 關鍵字「{keyword}」未出現在 {text}！")
    return screenshot(page, index, text, keyword, mobile_name, target_item)