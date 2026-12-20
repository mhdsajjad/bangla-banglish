@echo off
rem এই ফোল্ডারের লোকাল সার্ভার চালায় (শুধু এই পিসি থেকে খোলা যাবে)
cd /d "%~dp0"
start "" http://localhost:8777/
python server.py
