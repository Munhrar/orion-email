; Instalador oficial do Orion Email (NSIS proprio, pt-BR, icone Orion).
; Substitui o instalador gerado pela base, que na v0.2.0 saiu com nome,
; icone e idioma da base. Aqui nome/icone/idioma sao do Orion por
; construcao: se compilar, e Orion em portugues.
; Defines vindos do workflow: BIN (pasta dist/bin), EXE (executavel
; principal dentro de BIN), VERSAO.
Unicode True
RequestExecutionLevel admin
SetCompressor /SOLID lzma

!ifndef BIN
  !error "Defina BIN (pasta do programa compilado)"
!endif
!ifdef EXE
  !undef EXE
!endif
!define EXE "orion-email.exe"
!ifndef VERSAO
  !define VERSAO "0.3.1"
!endif

!include "MUI2.nsh"
!include "LogicLib.nsh"

Name "Orion Email"
BrandingText "Orion Email ${VERSAO}"
OutFile "Orion-Email-${VERSAO}-instalador.exe"
InstallDir "$PROGRAMFILES64\Orion Email"
InstallDirRegKey HKLM "Software\Orion Email" "PastaInstalacao"
ShowInstDetails show
ShowUninstDetails show

!define MUI_ICON "..\assets\icones\orion.ico"
!define MUI_UNICON "..\assets\icones\orion.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Abrir o Orion Email agora"
!define MUI_FINISHPAGE_LINK "Pagina do Orion Email no GitHub"
!define MUI_FINISHPAGE_LINK_LOCATION "https://github.com/Munhrar/orion-email"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; Portugues (Brasil) e o unico idioma do instalador.
!insertmacro MUI_LANGUAGE "PortugueseBR"

VIProductVersion "0.3.1.0"
VIAddVersionKey /LANG=1046 "ProductName" "Orion Email"
VIAddVersionKey /LANG=1046 "FileDescription" "Instalador do Orion Email"
VIAddVersionKey /LANG=1046 "CompanyName" "Orion"
VIAddVersionKey /LANG=1046 "FileVersion" "${VERSAO}"
VIAddVersionKey /LANG=1046 "ProductVersion" "${VERSAO}"
VIAddVersionKey /LANG=1046 "LegalCopyright" "Orion Email - codigo aberto (MPL-2.0)"

; Remove instalacao anterior (Orion Email antigo ou a base com outro
; nome) para nunca ficarem duas versoes. O perfil com as contas fica
; em %APPDATA% e NAO e tocado.
Function RemoverAntiga
  ; Fecha o programa se estiver aberto
  nsExec::ExecToLog 'taskkill /IM "${EXE}" /F'
  Sleep 800
  ; Desinstaladores registrados (Orion antigo / base)
  ReadRegStr $0 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "UninstallString"
  ${If} $0 != ""
    ExecWait '$0 /S _?=$INSTDIR'
  ${EndIf}
  ; Limpa a pasta de destino antes de copiar (atualizacao por cima)
  ${If} $INSTDIR != ""
    ${If} ${FileExists} "$INSTDIR\orion-version.txt"
    ${OrIf} ${FileExists} "$INSTDIR\Desinstalar Orion Email.exe"
      RMDir /r "$INSTDIR"
    ${ElseIf} ${FileExists} "$INSTDIR\orion-email.exe"
      RMDir /r "$INSTDIR"
    ${ElseIf} ${FileExists} "$INSTDIR\*.exe"
      MessageBox MB_OK|MB_ICONSTOP "A pasta escolhida ja contem arquivos e nao e uma instalacao do Orion Email. Escolha outra pasta. Nada foi apagado."
      Abort
    ${EndIf}
  ${EndIf}
FunctionEnd

Section "Orion Email" SecPrincipal
  SectionIn RO
  Call RemoverAntiga
  SetOutPath "$INSTDIR"
  File /r "${BIN}\*.*"
  ; Icone do Orion junto ao programa (atalhos usam ele)
  File "/oname=orion-email.ico" "..\assets\icones\orion.ico"
  WriteUninstaller "$INSTDIR\Desinstalar Orion Email.exe"
  Delete "$INSTDIR\Atualizar Orion Email.bat"
  Delete "$INSTDIR\Configurar Orion Nuvem.bat"
  ; Cliente de e-mail padrao / mailto
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email" "" "Orion Email"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities" "ApplicationName" "Orion Email"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities" "ApplicationDescription" "Cliente de e-mail Orion Email"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities\URLAssociations" "mailto" "OrionEmail.mailto"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities\FileAssociations" ".eml" "OrionEmail.eml"
  WriteRegStr HKLM "Software\RegisteredApplications" "Orion Email" "Software\Clients\Mail\Orion Email\Capabilities"
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto" "" "URL:Orion Email"
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto" "URL Protocol" ""
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto\shell\open\command" "" '"$INSTDIR\orion-email.exe" -compose "%1"'
  WriteRegStr HKLM "Software\Classes\OrionEmail.eml" "" "Mensagem de e-mail (Orion Email)"
  WriteRegStr HKLM "Software\Classes\OrionEmail.eml\shell\open\command" "" '"$INSTDIR\orion-email.exe" "%1"'
  ; Ajudante interno (native messaging) - nao e para o usuario clicar
  CreateDirectory "$INSTDIR\orion-interno"
  FileOpen $1 "$INSTDIR\orion-interno\orion-nuvem-host.json" w
  FileWrite $1 '{ "name": "orion_nuvem", "description": "Ajudante interno do Orion Email", "path": "orion-nuvem-host.bat", "type": "stdio", "allowed_extensions": ["freya-ia@orion-email", "orion-nuvem@orion-email"] }'
  FileClose $1
  WriteRegStr HKLM "Software\Mozilla\NativeMessagingHosts\orion_nuvem" "" "$INSTDIR\orion-interno\orion-nuvem-host.json"

  ; Atalhos com icone Orion
  CreateShortcut "$DESKTOP\Orion Email.lnk" "$INSTDIR\${EXE}" "" "$INSTDIR\orion-email.ico"
  CreateDirectory "$SMPROGRAMS\Orion Email"
  CreateShortcut "$SMPROGRAMS\Orion Email\Orion Email.lnk" "$INSTDIR\${EXE}" "" "$INSTDIR\orion-email.ico"
  CreateShortcut "$SMPROGRAMS\Orion Email\Desinstalar Orion Email.lnk" "$INSTDIR\Desinstalar Orion Email.exe" "" "$INSTDIR\orion-email.ico"

  ; Registro: aparece como "Orion Email" em Aplicativos instalados
  WriteRegStr HKLM "Software\Orion Email" "PastaInstalacao" "$INSTDIR"
  WriteRegStr HKLM "Software\Orion Email" "Versao" "${VERSAO}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "DisplayName" "Orion Email"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "DisplayVersion" "${VERSAO}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "Publisher" "Orion"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "DisplayIcon" "$INSTDIR\orion-email.ico"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "UninstallString" '"$INSTDIR\Desinstalar Orion Email.exe"'
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "URLInfoAbout" "https://github.com/Munhrar/orion-email"
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "NoModify" 1
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "NoRepair" 1
SectionEnd

Section "Uninstall"
  nsExec::ExecToLog 'taskkill /IM "${EXE}" /F'
  Sleep 500
  ${If} ${FileExists} "$INSTDIR\orion-version.txt"
  ${OrIf} ${FileExists} "$INSTDIR\Desinstalar Orion Email.exe"
    RMDir /r "$INSTDIR"
  ${Else}
    MessageBox MB_OK|MB_ICONSTOP "Esta pasta nao parece ser do Orion Email. Nada foi apagado."
    Abort
  ${EndIf}
  Delete "$DESKTOP\Orion Email.lnk"
  RMDir /r "$SMPROGRAMS\Orion Email"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email"
  DeleteRegKey HKLM "Software\Orion Email"
  ; O perfil (contas e emails em %APPDATA%) e preservado de proposito.
SectionEnd
