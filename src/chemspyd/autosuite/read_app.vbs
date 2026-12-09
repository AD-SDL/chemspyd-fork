' C:\Windows\System32\WScript.exe = WScript.exe
Dim ScriptHost : ScriptHost = Mid(WScript.FullName, InStrRev(WScript.FullName, "\") + 1, Len(WScript.FullName))

Dim oWs : Set oWs = CreateObject("WScript.Shell")
Dim oProcEnv : Set oProcEnv = oWs.Environment("Process")

' Running 64-bit version of WScript.exe/Cscript.exe? Call script again in x86 script host and then exit.
If InStr(LCase(WScript.FullName), LCase(oProcEnv("windir") & "\System32\")) And oProcEnv("PROCESSOR_ARCHITECTURE") = "AMD64" Then
    ' rebuild arguments
    If Not WScript.Arguments.Count = 0 Then
        Dim sArg, Arg
        sArg = ""
        For Each Arg In Wscript.Arguments
              sArg = sArg & " " & """" & Arg & """"
        Next
    End If

    Dim sCmd : sCmd = """" &  oProcEnv("windir") & "\SysWOW64\" & ScriptHost & """" & " """ & WScript.ScriptFullName & """" & sArg '& " 2> .\src\chemspyd\autosuite\errors.txt"
    'WScript.Echo "Call " & sCmd
    oWs.Run sCmd
    WScript.Quit
End If

Sub IncludeFile(fSpec)
    With CreateObject("Scripting.FileSystemObject")
       executeGlobal .openTextFile(fSpec).readAll()
    End With
End Sub

' get command arguments
Set colArgs = WScript.Arguments.Named
ManagerAppFileName = colArgs.Item("manager")
JsonFileName = colArgs.Item("json")
UtilsFileName = colArgs.Item("utils")
ConfigFileName = colArgs.Item("config")

' include functions from other .vbs files
IncludeFile(UtilsFileName)

Const ForReading = 1, ForWriting = 2, ForAppending = 8
Dim StdOut : Set StdOut = CreateObject("Scripting.FileSystemObject").GetStandardStream(1)

' On Error Resume Next ' This will catch all the errors and will write them to console so Python can see them

Set fso = CreateObject("Scripting.FileSystemObject")

' Open the file for output.
Set JsonFile = fso.OpenTextFile(JsonFileName, ForWriting, True)

Set ASApp = CreateObject("Chemspeed.Application")
ASApp.Open(ManagerAppFileName)

' Stdout.WriteLine("Number of Zones: " & ASApp.Zones.Count)

JsonFile.WriteLine("{") ' open JSON

' StdOut.WriteLine(ASApp.Elements.Count)

For i = 0 To (ASApp.Zones.Count - 1)

    Dim ElementType: ElementType = ASApp.Zones(i).Wells(0).Parent.Type
    ElementName = ReadIni( ConfigFileName, "element_names", ElementType )

    ' Stdout.WriteLine(ElementName & ": " & TasksASApp.Zones(i).Wells.Count)

    JsonFile.WriteLine(vbTab & """" & ASApp.Zones(i).Name & """: {") ' "ISYNTH": {
    JsonFile.WriteLine(vbTab & vbTab & """no_wells"": " & ASApp.Zones(i).Wells.Count & ",")
    JsonFile.WriteLine(vbTab & vbTab & """max_volume"": " & """$USER-INPUT$""" & ",")
    JsonFile.WriteLine(vbTab & vbTab & """default_quantity"": " & """$USER-INPUT$""" & ",")

    keys = Array("addable_liquid", "removable_liquid", "addable_solid", "removable_solid", "thermostat", "stir", "reflux", "vacuum_pump", "drawer", "environment")
    For Each k in keys
        ElementInlcuded = ArrayContains(ReadIniAsArray( ConfigFileName, k, "elements" ), ElementName)
        If ElementInlcuded Then
            JsonFile.WriteLine(vbTab & vbTab & """" & k & """: " & ReadIni(ConfigFileName, k, "true_value") & ",")
        Else
            JsonFile.WriteLine(vbTab & vbTab & """" & k & """: " & ReadIni(ConfigFileName, k, "false_value") & ",")
        End If

        extras = ReadIniAsArray( ConfigFileName, k, "extras" )
        If UBound(extras) > 0 Then ' there are >1 items in extras
            For j=LBound(extras) to UBound(extras)
                subkey = (k & "." & extras(j))
                If ElementInlcuded Then
                    JsonFile.WriteLine(vbTab & vbTab & """" & k & "_" & extras(j) & """: " & ReadIni(ConfigFileName, subkey, "true_value") & ",")
                Else
                    JsonFile.WriteLine(vbTab & vbTab & """" & k & "_" & extras(j) & """: " & ReadIni(ConfigFileName, subkey, "false_value") & ",")
                End If
            Next
        ElseIf UBound(extras) = 0 Then ' there is 1 item in extras
            subkey = (k & "." & extras(0))
            If ElementInlcuded Then
                JsonFile.WriteLine(vbTab & vbTab & """" & k & "_" & extras(0) & """: " & ReadIni(ConfigFileName, subkey, "true_value") & ",")
            Else
                JsonFile.WriteLine(vbTab & vbTab & """" & k & "_" & extras(0) & """: " & ReadIni(ConfigFileName, subkey, "false_value") & ",")
            End If
        End If

    Next

    ' states section
    JsonFile.WriteLine(vbTab & vbTab & """states"": {")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """default"": " & """" &  ASApp.Zones(i).Name & """")
    JsonFile.WriteLine(vbTab & vbTab & "},")
    
    ' debugging section
    JsonFile.WriteLine(vbTab & vbTab & """debugging"": {")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """type"": " & ElementType & ",")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """ElementName"": """ & ElementName & """,")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """well_type"": " & ASApp.Zones(i).WellEnumeration & ",")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """height"": " & ASApp.Zones(i).Wells(0).VialHeight("mm") & ",")
    JsonFile.WriteLine(vbTab & vbTab & vbTab & """diameter"": " & ASApp.Zones(i).Wells(0).Diameter("mm"))
    JsonFile.WriteLine(vbTab & vbTab & "}")

    If i=(ASApp.Zones.Count - 1) Then
        JsonFile.WriteLine(vbTab & "}")
    Else
        JsonFile.WriteLine(vbTab & "},")
    End If
Next

JsonFile.WriteLine("}") ' close JSON

JsonFile.Close()

ASApp.Close()

' StdOut.WriteLine("AFTER:" & TasksASApp.Zones.Count)

' TasksASApp.SaveAs(OutputAppFileName)

' TasksASApp.Close()

' If Err.Number <> 0 Then ' If there is an error
'     WScript.Echo("ERROR4Py: " & Err.Description) ' This writes the error in the console for Python
' End If