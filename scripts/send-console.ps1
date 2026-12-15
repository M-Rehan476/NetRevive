param(
    [Parameter(Mandatory = $true)][string]$Vm,
    [Parameter(Mandatory = $true)][string]$Text,
    [switch]$Enter
)

$ErrorActionPreference = 'Stop'
$vbox = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
$keys = @{
    a=0x1e; b=0x30; c=0x2e; d=0x20; e=0x12; f=0x21; g=0x22; h=0x23
    i=0x17; j=0x24; k=0x25; l=0x26; m=0x32; n=0x31; o=0x18; p=0x19
    q=0x10; r=0x13; s=0x1f; t=0x14; u=0x16; v=0x2f; w=0x11; x=0x2d
    y=0x15; z=0x2c
    '0'=0x0b; '1'=0x02; '2'=0x03; '3'=0x04; '4'=0x05
    '5'=0x06; '6'=0x07; '7'=0x08; '8'=0x09; '9'=0x0a
    ' '=0x39; '/'=0x35; '.'=0x34; '-'=0x0c; '='=0x0d; ','=0x33; ':'=0x27
    '+'=0x0d; '('=0x0a; ')'=0x0b; "'"=0x28; '"'=0x28; ';'=0x27
}
$scan = @()
foreach ($ch in $Text.ToCharArray()) {
    $character = [string]$ch
    $lower = $character.ToLowerInvariant()
    if (-not $keys.ContainsKey($lower)) { throw "Unsupported console character: $character" }
    $code = [int]$keys[$lower]
    if (($character -cne $lower) -or ($character -in @(':','+','(',')','"'))) { $scan += '2a' }
    $scan += ('{0:x2}' -f $code)
    $scan += ('{0:x2}' -f ($code + 128))
    if (($character -cne $lower) -or ($character -in @(':','+','(',')','"'))) { $scan += 'aa' }
}
if ($scan.Count) {
    & $vbox controlvm $Vm keyboardputscancode @scan
    if ($LASTEXITCODE -ne 0) { throw 'VirtualBox keyboard injection failed' }
}
if ($Enter) {
    & $vbox controlvm $Vm keyboardputscancode 1c 9c
    if ($LASTEXITCODE -ne 0) { throw 'VirtualBox Enter key failed' }
}
