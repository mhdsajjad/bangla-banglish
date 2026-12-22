' Desktop shortcut eta chalay: server lukiye chalu kore, tarpor alada app window-te khole
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
url = "http://localhost:8777/"

Function Alive()
  On Error Resume Next
  Set h = CreateObject("WinHttp.WinHttpRequest.5.1")
  h.SetTimeouts 500, 500, 500, 1000
  h.Open "GET", "http://127.0.0.1:8777/", False  ' localhost age IPv6 khoje, tai deri hoy
  h.Send
  Alive = (Err.Number = 0)
End Function

If Not Alive() Then
  sh.Run "python server.py", 0, False  ' 0 = kalo window dekhabe na
  For i = 1 To 20
    If Alive() Then Exit For
    WScript.Sleep 300
  Next
End If
If Alive() Then
  sh.Run "chrome --app=" & url
Else
  MsgBox "Server chalu hoyni. start.bat chaliye error ta dekho.", 48, "Banglish"
End If
