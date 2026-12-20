@echo off
rem এই ফোল্ডারের লোকাল সার্ভার চালায় (শুধু এই পিসি থেকে খোলা যাবে)
cd /d "%~dp0"
rem কথা চেনা Chrome-এ চলে (Brave-এ চলে না), তাই Chrome-এ খোলাই; না থাকলে ডিফল্ট ব্রাউজার
start "" chrome http://localhost:8777/ 2>nul || start "" http://localhost:8777/
python server.py
