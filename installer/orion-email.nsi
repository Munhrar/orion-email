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
  !define VERSAO "0.3.2"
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

VIProductVersion "0.3.2.0"
VIAddVersionKey /LANG=1046 "ProductName" "Orion Email"
VIAddVersionKey /LANG=1046 "FileDescription" "Instalador do Orion Email"
VIAddVersionKey /LANG=1046 "CompanyName" "Orion"
VIAddVersionKey /LANG=1046 "FileVersion" "${VERSAO}"
VIAddVersionKey /LANG=1046 "ProductVersion" "${VERSAO}"
VIAddVersionKey /LANG=1046 "LegalCopyright" "Orion Email - codigo aberto (MPL-2.0)"

; O instalador NSIS e 32 bits, mas o Orion Email e 64 bits: sem
; SetRegView 64 tudo cai em WOW6432Node e o atualizador interno
; (PowerShell 64 bits) nao le a pasta de instalacao (B-F1). Toda
; leitura/escrita de registro aqui e na vista 64; a entrada antiga
; WOW6432Node e lida para migrar e depois limpa, para nao ficar
; orfa duplicada em Aplicativos. Native messaging continua legivel:
; o programa le o host na vista 64 (a 32 era so a primeira checada).
Function .onInit
  SetRegView 64
  ReadRegStr $R0 HKLM "Software\Orion Email" "PastaInstalacao"
  ${If} $R0 == ""
    SetRegView 32
    ReadRegStr $R0 HKLM "Software\Orion Email" "PastaInstalacao"
    SetRegView 64
  ${EndIf}
  ; So sugere a pasta antiga se ninguem escolheu outra (ex.: /D=).
  ${If} $R0 != ""
  ${AndIf} $INSTDIR == "$PROGRAMFILES64\Orion Email"
    StrCpy $INSTDIR $R0
  ${EndIf}
FunctionEnd

Function un.onInit
  SetRegView 64
FunctionEnd

; Limpa a entrada antiga da vista 32 bits (WOW6432Node). Classes
; NAO entra: HKLM\Software\Classes e compartilhada entre 32/64,
; apagar aqui apagaria a chave boa escrita na vista 64.
!macro LimparRegistro32 PREFIX
Function ${PREFIX}LimparRegistro32
  SetRegView 32
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email"
  DeleteRegKey HKLM "Software\Orion Email"
  DeleteRegKey HKLM "Software\Clients\Mail\Orion Email"
  DeleteRegValue HKLM "Software\RegisteredApplications" "Orion Email"
  DeleteRegKey HKLM "Software\Mozilla\NativeMessagingHosts\orion_nuvem"
  SetRegView 64
FunctionEnd
!macroend
!insertmacro LimparRegistro32 ""
!insertmacro LimparRegistro32 "un."

; Remove instalacao anterior (Orion Email antigo ou a base com outro
; nome) para nunca ficarem duas versoes. O perfil com as contas fica
; em %APPDATA% e NAO e tocado.
Function RemoverAntiga
  SetRegView 64
  ; Fecha o programa se estiver aberto
  nsExec::ExecToLog 'taskkill /IM "${EXE}" /F'
  Sleep 800
  ; Pasta da instalacao antiga: vista 64 primeiro, depois a antiga
  ; vista 32 (WOW6432Node) de quem instalou versao anterior.
  ReadRegStr $R1 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "InstallLocation"
  ReadRegStr $R0 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "UninstallString"
  ${If} $R1 == ""
    SetRegView 32
    ReadRegStr $R1 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "InstallLocation"
    ${If} $R0 == ""
      ReadRegStr $R0 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Orion Email" "UninstallString"
    ${EndIf}
    SetRegView 64
  ${EndIf}
  ; Sem InstallLocation: a pasta antiga sai do UninstallString
  ; (tira as aspas e corta na ultima barra).
  ${If} $R1 == ""
  ${AndIf} $R0 != ""
    StrLen $R4 $R0
    StrCpy $R5 0
    StrCpy $R6 -1
    ${DoWhile} $R5 < $R4
      StrCpy $R3 $R0 1 $R5
      ${If} $R3 == "$\u005C"
        StrCpy $R6 $R5
      ${EndIf}
      IntOp $R5 $R5 + 1
    ${Loop}
    ${If} $R6 > 0
      StrCpy $R1 $R0 $R6
      StrCpy $R3 $R1 1
      ${If} $R3 == "$\""
        StrLen $R4 $R1
        IntOp $R4 $R4 - 1
        StrCpy $R1 $R1 $R4 1
      ${EndIf}
    ${EndIf}
  ${EndIf}
  ; Instalando em pasta DIFERENTE: desinstala a antiga com o _?= da
  ; pasta ANTIGA (B-P4; antes ia a nova e a antiga ficava orfa),
  ; confere o resultado e aborta em portugues se nao remover --
  ; nunca duas versoes.
  ${If} $R1 != ""
  ${AndIf} $R1 != $INSTDIR
    ${If} ${FileExists} "$R1\Desinstalar Orion Email.exe"
      DetailPrint "Removendo a versao anterior em $R1..."
      ExecWait '"$R1\Desinstalar Orion Email.exe" /S _?=$R1' $R7
      Delete "$R1\Desinstalar Orion Email.exe"
      RMDir "$R1"
      ${If} $R7 != 0
      ${OrIf} ${FileExists} "$R1\orion-email.exe"
      ${OrIf} ${FileExists} "$R1\orion-version.txt"
        MessageBox MB_OK|MB_ICONSTOP "Nao consegui remover a versao anterior do Orion Email em $R1. Feche o programa e desinstale a versao anterior em Configuracoes > Aplicativos, depois instale de novo. Nada foi instalado, para nao ficarem duas versoes."
        Abort
      ${EndIf}
    ${ElseIf} ${FileExists} "$R1\orion-version.txt"
    ${OrIf} ${FileExists} "$R1\orion-email.exe"
      MessageBox MB_OK|MB_ICONSTOP "Existe uma versao anterior do Orion Email em $R1, mas o desinstalador dela nao foi encontrado. Remova essa pasta ou desinstale em Configuracoes > Aplicativos, depois instale de novo. Nada foi instalado, para nao ficarem duas versoes."
      Abort
    ${EndIf}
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
  SetRegView 64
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
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities" "ApplicationIcon" "$INSTDIR\orion-email.ico,0"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities\URLAssociations" "mailto" "OrionEmail.mailto"
  WriteRegStr HKLM "Software\Clients\Mail\Orion Email\Capabilities\FileAssociations" ".eml" "OrionEmail.eml"
  WriteRegStr HKLM "Software\RegisteredApplications" "Orion Email" "Software\Clients\Mail\Orion Email\Capabilities"
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto" "" "URL:Orion Email"
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto" "URL Protocol" ""
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto\DefaultIcon" "" "$INSTDIR\orion-email.ico,0"
  ; -osint: padrao da base contra injecao de argumento via link mailto.
  WriteRegStr HKLM "Software\Classes\OrionEmail.mailto\shell\open\command" "" '"$INSTDIR\orion-email.exe" -osint -compose "%1"'
  WriteRegStr HKLM "Software\Classes\OrionEmail.eml" "" "Mensagem de e-mail (Orion Email)"
  WriteRegStr HKLM "Software\Classes\OrionEmail.eml\DefaultIcon" "" "$INSTDIR\orion-email.ico,0"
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
  ; Entrada antiga WOW6432Node sai depois de escrever a vista 64.
  Call LimparRegistro32
SectionEnd

Section "Uninstall"
  SetRegView 64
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
  DeleteRegKey HKLM "Software\Clients\Mail\Orion Email"
  DeleteRegValue HKLM "Software\RegisteredApplications" "Orion Email"
  DeleteRegKey HKLM "Software\Classes\OrionEmail.mailto"
  DeleteRegKey HKLM "Software\Classes\OrionEmail.eml"
  DeleteRegKey HKLM "Software\Mozilla\NativeMessagingHosts\orion_nuvem"
  Call un.LimparRegistro32
  ; O perfil (contas e emails em %APPDATA%) e preservado de proposito.
SectionEnd
