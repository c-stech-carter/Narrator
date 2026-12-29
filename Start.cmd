@echo off
setlocal
cd /d "%~dp0"
if exist ".ready" if exist ".venv\Scripts\python.exe" if exist "voices-v1.0.bin" if exist "kokoro-v1.0.onnx" goto run
echo First launch: downloading Python, speech tools and voices. Please keep this window open.
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; function GetNarratorAsset($url,$file,$hash){if(!(Test-Path $file) -or (Get-FileHash $file).Hash -ne $hash){Write-Host Downloading $file;Invoke-WebRequest -UseBasicParsing $url -OutFile ($file+'.part');if((Get-FileHash ($file+'.part')).Hash -ne $hash){throw 'Download verification failed'};Move-Item ($file+'.part') $file -Force}}; GetNarratorAsset 'https://github.com/astral-sh/uv/releases/download/0.8.22/uv-x86_64-pc-windows-msvc.zip' 'uv.zip' '5049375aa2a5162f132b2c1cb992e25d42d47d934cab8c174dbe6f60973dcc12'; Expand-Archive -Path uv.zip -DestinationPath runtime -Force; $base='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'; GetNarratorAsset ($base+'kokoro-v1.0.onnx') 'kokoro-v1.0.onnx' '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5'; GetNarratorAsset ($base+'voices-v1.0.bin') 'voices-v1.0.bin' 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'"
if errorlevel 1 goto failed
set "UV_PYTHON_INSTALL_DIR=%CD%\runtime\python"
runtime\uv.exe venv --managed-python --python 3.12 --allow-existing .venv
if errorlevel 1 goto failed
runtime\uv.exe pip install --python .venv\Scripts\python.exe kokoro-onnx==0.4.9 imageio-ffmpeg==0.8.2
if errorlevel 1 goto failed
echo ready>.ready
:run
if /i "%~1"=="--smoke" goto smoke
.venv\Scripts\python.exe app.py
if not errorlevel 1 exit /b 0
:failed
echo Narrator stopped. See the message above and README.md.
if /i "%~1"=="--smoke" exit /b 1
pause
exit /b 1

:smoke
.venv\Scripts\python.exe smoke.py
exit /b %errorlevel%
