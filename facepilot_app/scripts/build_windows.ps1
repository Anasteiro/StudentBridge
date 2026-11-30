$ErrorActionPreference = "Stop"

$RootDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RootDir

if ($env:OS -ne "Windows_NT") {
    throw "Build FacePilot.exe on Windows; this script requires Windows."
}

if ([System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne "X64") {
    throw "Build FacePilot.exe on an x64 Windows system."
}

$PythonExe = $env:PYTHON
if (-not $PythonExe) {
    $PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
    if (-not $PythonLauncher) {
        throw "Python 3.12 x64 and the Windows Python launcher (py) are required."
    }

    $PythonExe = & $PythonLauncher.Source -3.12 -c "import sys; print(sys.executable)"
    if ($LASTEXITCODE -ne 0) {
        throw "Python 3.12 was not found. Install Python 3.12 x64 or set PYTHON."
    }
    $PythonExe = ($PythonExe | Select-Object -Last 1).Trim()
}

& $PythonExe -c "import platform, struct, sys; assert sys.version_info[:2] == (3, 12); assert struct.calcsize('P') == 8 and platform.machine().lower() in ('amd64', 'x86_64')"
if ($LASTEXITCODE -ne 0) {
    throw "The selected interpreter must be native x64 Python 3.12."
}

# New venv name: the old one had MediaPipe 1.2.3 (analytics uploader); FacePilot now pins 0.10.21.
$BuildEnv = Join-Path $RootDir ".build\windows-x86_64-mp0.10.21-venv"
$BuildPython = Join-Path $BuildEnv "Scripts\python.exe"
if (-not (Test-Path $BuildPython)) {
    & $PythonExe -m venv $BuildEnv
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the isolated Windows build environment."
    }
}

& $BuildPython -m pip install `
    --requirement (Join-Path $RootDir "requirements.txt") `
    --requirement (Join-Path $RootDir "requirements-windows-build.txt")
if ($LASTEXITCODE -ne 0) {
    throw "Could not install FacePilot's Windows build requirements."
}

$Model = Join-Path $RootDir "src\face_landmarker.task"
if (-not (Test-Path $Model)) {
    & $BuildPython (Join-Path $RootDir "..\facepilot\setup.py") --model-only --out $Model
    if ($LASTEXITCODE -ne 0) { throw "Could not get the Face Landmarker model." }
}

$DistPath = Join-Path $RootDir "dist\windows-x86_64"
$WorkPath = Join-Path $RootDir "build\windows-x86_64"
$SpecPath = Join-Path $RootDir "FacePilot.windows.spec"
& $BuildPython -m PyInstaller `
    --noconfirm `
    --clean `
    --distpath $DistPath `
    --workpath $WorkPath `
    $SpecPath
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed to build FacePilot.exe."
}

$Exe = Join-Path $DistPath "FacePilot.exe"
& $BuildPython (Join-Path $RootDir "scripts\scan_network_logger.py") $Exe
if ($LASTEXITCODE -ne 0) { throw "Privacy scan failed: the package contains an analytics/telemetry client." }

$Report = Join-Path $DistPath "selftest.txt"
$env:FACEPILOT_SELFTEST = "1"; $env:FACEPILOT_SELFTEST_OUT = $Report
$p = Start-Process -FilePath $Exe -PassThru -WindowStyle Hidden
if (-not $p.WaitForExit(180000)) { Stop-Process -Id $p.Id -Force; throw "FacePilot.exe self-test did not finish in 3 minutes (a crash dialog?)." }
Remove-Item Env:FACEPILOT_SELFTEST, Env:FACEPILOT_SELFTEST_OUT
Get-Content $Report
if ($p.ExitCode -ne 0) { throw "FacePilot.exe self-test failed (exit $($p.ExitCode))." }

$Hash = (Get-FileHash $Exe -Algorithm SHA256).Hash.ToLower()
Set-Content -Path (Join-Path $DistPath "FacePilot.exe.sha256") -Value "$Hash  FacePilot.exe" -Encoding ascii
Write-Host "Built: $Exe"
Write-Host "SHA-256: $Hash"
