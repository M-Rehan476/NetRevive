<# Run the fixed read-only client checks in an already logged-in Ubuntu VM.
   No file is installed in the guest; review the screenshot, then paste its JSON
   into the localhost dashboard's Client diagnostics box. #>
param([string]$Vm = 'NetRevive-Client')

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$probe = Join-Path $projectRoot 'netrevive\client_diagnostics.py'
$vbox = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
$image = Join-Path $projectRoot 'lab-assets\client-diagnostic.png'

if (-not (Test-Path -LiteralPath $python)) { throw 'Project Python environment is missing' }
if (-not (Test-Path -LiteralPath $probe)) { throw 'Client probe source is missing' }
$state = & $vbox showvminfo $Vm --machinereadable
if ($LASTEXITCODE -ne 0 -or -not ($state -match 'VMState="running"')) {
    throw 'The Ubuntu client VM must be running at an authenticated shell prompt'
}

$compressed = & $python -c 'import pathlib,zlib,base64,sys;print(base64.b64encode(zlib.compress(pathlib.Path(sys.argv[1]).read_bytes(),9)).decode())' $probe
if ($LASTEXITCODE -ne 0 -or -not $compressed) { throw 'Could not encode the client probe' }
$command = 'python3 -c "import zlib,base64;exec(zlib.decompress(base64.b64decode(' + "'" + $compressed + "'" + ')))"'

for ($offset = 0; $offset -lt $command.Length; $offset += 80) {
    $count = [Math]::Min(80, $command.Length - $offset)
    & (Join-Path $PSScriptRoot 'send-console.ps1') -Vm $Vm -Text $command.Substring($offset, $count)
}
& (Join-Path $PSScriptRoot 'send-console.ps1') -Vm $Vm -Text ' ' -Enter
Start-Sleep -Seconds 8
& $vbox controlvm $Vm screenshotpng $image
if ($LASTEXITCODE -ne 0) { throw 'Could not capture the Ubuntu console' }
Write-Output "Client probe result: $image"
