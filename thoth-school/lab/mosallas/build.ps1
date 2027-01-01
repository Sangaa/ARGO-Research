# Builds «مثلث تحوت» by hand: no Gradle, only the SDK's own tools.
$ErrorActionPreference = "Stop"
$root = "D:\THOTH_LAB\mosallas"
$bt = "D:\Android\Sdk\build-tools\36.0.0"
$jar = "D:\Android\Sdk\platforms\android-36\android.jar"
$jdk = "C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot\bin"
$env:JAVA_HOME = Split-Path $jdk; $env:PATH = "$jdk;" + $env:PATH
Set-Location $root
Remove-Item -Recurse -Force out -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force out\classes, out\dex | Out-Null
& "$bt\aapt2.exe" link -o out\base.apk -I $jar --manifest AndroidManifest.xml --min-sdk-version 24 --target-sdk-version 34
if ($LASTEXITCODE) { throw "aapt2 failed" }
$srcs = Get-ChildItem -Recurse src -Filter *.java | % { $_.FullName }
& "$jdk\javac.exe" -encoding UTF-8 --release 8 -classpath $jar -d out\classes $srcs 2>&1 | Out-Host
if ($LASTEXITCODE) { throw "javac failed" }
$cls = Get-ChildItem -Recurse out\classes -Filter *.class | % { $_.FullName }
& "$bt\d8.bat" --min-api 24 --lib $jar --output out\dex $cls
if ($LASTEXITCODE) { throw "d8 failed" }
Copy-Item out\base.apk out\unsigned.apk
Push-Location out\dex; & "$jdk\jar.exe" uf ..\unsigned.apk classes.dex; Pop-Location
& "$bt\zipalign.exe" -f 4 out\unsigned.apk out\aligned.apk
if (-not (Test-Path thoth.keystore)) {
  cmd /c """$jdk\keytool.exe"" -genkeypair -keystore thoth.keystore -storepass thothlab -keypass thothlab -alias thoth -keyalg RSA -keysize 2048 -validity 3650 -dname ""CN=THOTH lab"" 2>nul"
}
& "$bt\apksigner.bat" sign --ks thoth.keystore --ks-pass pass:thothlab --out out\mosallas.apk out\aligned.apk
if ($LASTEXITCODE) { throw "apksigner failed" }
& "$bt\apksigner.bat" verify out\mosallas.apk
"BUILT: $((Get-Item out\mosallas.apk).Length) bytes"


