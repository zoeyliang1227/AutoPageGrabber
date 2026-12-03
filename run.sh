# #!/bin/bash
 
# echo "======================================"
# echo " Cleaning previous test processes..."
# echo "======================================"
 
# # 清除可能殘留的 Chrome
# taskkill //F //IM chrome.exe > /dev/null 2>&1
 
# # 清除可能殘留的 Python
# # 注意：如果你的 Terminal 同時有其他 Python 程式在跑，這個會一起關掉
# taskkill //F //IM python.exe > /dev/null 2>&1
 
# # 稍微等一下，確保 process 完全釋放
# sleep 2
 
# echo "Process cleanup completed."
 
# # ======================================
# # 清理 Pabot 暫存資料
# # ======================================
 
# echo "Cleaning Pabot temporary files..."
 
# rm -rf pabot_results
# rm -rf results/pabot_results
 
# # Pabot 的 suite cache
# rm -f .pabotsuitenames
 
# echo "Pabot cache cleanup completed."
 
# # ======================================
# # 執行 Python 前置處理
# # ======================================
 
# echo "======================================"
# echo " Running robot_test.py"
# echo "======================================"
 
# python robot_test.py
 
# if [ $? -ne 0 ]; then
#     echo "robot_test.py failed."
#     exit 1
# fi
 
# # ======================================
# # 執行 Pabot
# # ======================================
 
# echo "======================================"
# echo " Running Pabot"
# echo "======================================"
 
# # pabot --processes 4 --testlevelsplit --outputdir results mobile.robot
# pabot --no-pabotlib --processes 4 --testlevelsplit --outputdir results mobile.robot
 
# PABOT_EXIT_CODE=$?
 
# if [ $PABOT_EXIT_CODE -ne 0 ]; then
#     echo "Pabot execution failed with exit code $PABOT_EXIT_CODE"
# else
#     echo "Pabot execution completed successfully."
# fi
 
# # ======================================
# # 清理可能殘留的 Chrome / Python
# # ======================================
 
# echo "Cleaning test processes..."
 
# taskkill //F //IM chrome.exe > /dev/null 2>&1
# taskkill //F //IM python.exe > /dev/null 2>&1
 
# sleep 2
 
# # ======================================
# # 資料處理
# # ======================================
 
# echo "======================================"
# echo " Running data_processing.py"
# echo "======================================"
 
# python data_processing.py
 
# if [ $? -eq 0 ]; then
#     echo "Python script data_processing.py executed successfully."
#     echo "Robot Framework results are available, check xlsx."
# else
#     echo "Python script data_processing.py encountered an error."
# fi

#!/bin/bash

# 執行 Robot Framework 測試
python robot_test.py
    # --testlevelsplit 把「每一個 test case」都視為一個獨立單位
    # --outputdir results 執行結果輸出到 results/ 資料夾
pabot --processes 4 --testlevelsplit --outputdir results mobile.robot
python data_processing.py

if [ $? -eq 0 ]; then
    echo 'Python script data_processing.py executed successfully.'
    echo 'Robot Framework results are available, check xlsx.'
    python archive_batch.py
else
    echo 'Python script data_processing.py encountered an error.'
fi

 