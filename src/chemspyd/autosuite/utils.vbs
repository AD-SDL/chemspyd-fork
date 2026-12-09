Function ReadIni( myFilePath, mySection, myKey )
    ' This function returns a value read from an INI file
    '
    ' Arguments:
    ' myFilePath  [string]  the (path and) file name of the INI file
    ' mySection   [string]  the section in the INI file to be searched
    ' myKey       [string]  the key whose value is to be returned
    '
    ' Returns:
    ' the [string] value for the specified key in the specified section
    '
    ' CAVEAT:     Will return a space if key exists but value is blank
    '
    ' Written by Keith Lacelle
    ' Modified by Denis St-Pierre and Rob van der Woude
    ' From https://www.robvanderwoude.com/vbstech_files_ini.php#ReadINI

    Const ForReading   = 1
    Const ForWriting   = 2
    Const ForAppending = 8

    Dim intEqualPos
    Dim objFSO, objIniFile
    Dim strFilePath, strKey, strLeftString, strLine, strSection

    Set objFSO = CreateObject( "Scripting.FileSystemObject" )

    ReadIni     = ""
    strFilePath = Trim( myFilePath )
    strSection  = Trim( mySection )
    strKey      = Trim( myKey )

    If objFSO.FileExists( strFilePath ) Then
        Set objIniFile = objFSO.OpenTextFile( strFilePath, ForReading, False )
        Do While objIniFile.AtEndOfStream = False
            strLine = Trim( objIniFile.ReadLine )

            ' Check if section is found in the current line
            If LCase( strLine ) = "[" & LCase( strSection ) & "]" Then
                strLine = Trim( objIniFile.ReadLine )

                ' Parse lines until the next section is reached
                Do While Left( strLine, 1 ) <> "["
                    ' Find position of equal sign in the line
                    intEqualPos = InStr( 1, strLine, "=", 1 )
                    If intEqualPos > 0 Then
                        strLeftString = Trim( Left( strLine, intEqualPos - 1 ) )
                        ' Check if item is found in the current line
                        If LCase( strLeftString ) = LCase( strKey ) Then
                            ReadIni = Trim( Mid( strLine, intEqualPos + 1 ) )
                            ' In case the item exists but value is blank
                            If ReadIni = "" Then
                                ReadIni = " "
                            End If
                            ' Abort loop when item is found
                            Exit Do
                        End If
                    End If

                    ' Abort if the end of the INI file is reached
                    If objIniFile.AtEndOfStream Then Exit Do

                    ' Continue with next line
                    strLine = Trim( objIniFile.ReadLine )
                Loop
            Exit Do
            End If
        Loop
        objIniFile.Close
    Else
        WScript.Echo strFilePath & " doesn't exists. Exiting..."
        Wscript.Quit 1
    End If
End Function

Function ReadIniAsArray( myFilePath, mySection, myKey )
    value = ReadIni( myFilePath, mySection, myKey )
    ReadIniAsArray = Split(value, ", ")
End Function

Function ArrayContains ( array , choice )
    ' Checks if the given choice exists in the give array
    
    For index=Lbound(array) to Ubound(array)

        ' 1 - for binary comparison "Case sensitive
        ' 0 - not case sensitive
        ' Stdout.WriteLine choice
        ' Stdout.WriteLine array(i)
        ' Stdout.WriteLine StrComp(array(i), choice , 0)
        If StrComp(array(index), choice , 0) = 0 Then
            ArrayContains = true
            Exit For
        Else
            ArrayContains = false
        End If

    Next
    
    If Ubound(array) = 0 Then
        If StrComp(array(0), choice , 0) = 0 Then
            ArrayContains = true
            ' MsgBox("Found " & choice & " at index " & i
        Else
            ArrayContains = false
            ' MsgBox "String not found!"
        End If
    End If

End Function



' Dim StdOut : Set StdOut = CreateObject("Scripting.FileSystemObject").GetStandardStream(1)

' path = "E:\Mohammad\U of T\Aspuru-Guzik Lab\chemspyd\src\chemspyd\autosuite\config.ini"
' ' a = ReadIni( "E:\Mohammad\U of T\Aspuru-Guzik Lab\chemspyd\src\chemspyd\autosuite\config.ini", "removable_solid", "elements" )
' ' Stdout.WriteLine a
' ' arr = Split(a, ", ")

' arr = ReadIniAsArray( path, "reflux", "extras" )

' Stdout.WriteLine "-------------------------"
' Stdout.WriteLine UBound(arr)
' Stdout.WriteLine arr(0)
' Stdout.WriteLine join(arr, " ~ ")
' Stdout.WriteLine "-------------------------"

' If ArrayContains(arr, "ISYNTH") Then
'     Stdout.WriteLine "HERE"
'     Stdout.WriteLine join(arr, ";")
' End If