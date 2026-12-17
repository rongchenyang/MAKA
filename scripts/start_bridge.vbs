' Hidden launcher for the MAKA->Dify bridge (no console window).
' Output goes to logs\bridge.log; secrets live in ..\.env.bridge (gitignored).
Option Explicit
Dim fso, sh, root, py, cmd, logPath, q
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh  = CreateObject("WScript.Shell")
q       = Chr(34)
root    = fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName))
py      = "C:\Program Files\Python311\python.exe"
If Not fso.FolderExists(root & "\logs") Then fso.CreateFolder(root & "\logs")
logPath = root & "\logs\bridge.log"
cmd = "cmd /c " & q & q & py & q & _
      " scripts\serve_maka.py --port 8800 >> " & q & logPath & q & " 2>&1" & q
sh.CurrentDirectory = root
sh.Run cmd, 0, False
