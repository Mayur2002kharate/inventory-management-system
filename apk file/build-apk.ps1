$ErrorActionPreference = "Stop"

$sdkRoot = if ($env:ANDROID_SDK_ROOT) {
    $env:ANDROID_SDK_ROOT
} elseif ($env:ANDROID_HOME) {
    $env:ANDROID_HOME
} else {
    Join-Path $env:LOCALAPPDATA "Android\Sdk"
}

$platformDir = Join-Path $sdkRoot "platforms\android-35"
$buildToolsDir = Join-Path $sdkRoot "build-tools\35.0.0"
$androidJar = Join-Path $platformDir "android.jar"
$aapt = Join-Path $buildToolsDir "aapt.exe"
$d8 = Join-Path $buildToolsDir "d8.bat"
$zipalign = Join-Path $buildToolsDir "zipalign.exe"
$apksigner = Join-Path $buildToolsDir "apksigner.bat"

foreach ($tool in @($androidJar, $aapt, $d8, $zipalign, $apksigner)) {
    if (-not (Test-Path $tool)) {
        throw "Required Android SDK tool not found: $tool"
    }
}

$java = Get-Command java -ErrorAction Stop
$javac = Get-Command javac -ErrorAction Stop
$jar = Get-Command jar -ErrorAction Stop
$keytool = Get-Command keytool -ErrorAction Stop
$buildDir = Join-Path $env:TEMP ("inventory-apk-" + [guid]::NewGuid().ToString("N"))
$classesDir = Join-Path $buildDir "classes"
$dexDir = Join-Path $buildDir "dex"
$unsignedApk = Join-Path $buildDir "unsigned.apk"
$alignedApk = Join-Path $buildDir "aligned.apk"
$outputApk = Join-Path $PSScriptRoot "InventoryManagement.apk"
$keystore = Join-Path (Join-Path $env:USERPROFILE ".android") "debug.keystore"

try {
    New-Item -ItemType Directory -Path $classesDir, $dexDir -Force | Out-Null

    & $javac.Source -source 8 -target 8 -bootclasspath $androidJar -classpath $androidJar `
        -d $classesDir (Join-Path $PSScriptRoot "src\com\mayur\inventoryapp\MainActivity.java")
    if ($LASTEXITCODE -ne 0) { throw "Java compilation failed with exit code $LASTEXITCODE." }

    $classesJar = Join-Path $buildDir "classes.jar"
    & $jar.Source cf $classesJar -C $classesDir .
    if ($LASTEXITCODE -ne 0) { throw "Creating the classes archive failed with exit code $LASTEXITCODE." }

    & $d8 --min-api 23 --lib $androidJar --output $dexDir $classesJar
    if ($LASTEXITCODE -ne 0) { throw "DEX compilation failed with exit code $LASTEXITCODE." }

    & $aapt package -f -M (Join-Path $PSScriptRoot "AndroidManifest.xml") `
        -S (Join-Path $PSScriptRoot "res") -I $androidJar -F $unsignedApk
    if ($LASTEXITCODE -ne 0) { throw "Packaging the Android manifest failed with exit code $LASTEXITCODE." }

    & $jar.Source uf $unsignedApk -C $dexDir classes.dex
    if ($LASTEXITCODE -ne 0) { throw "Adding compiled app code failed with exit code $LASTEXITCODE." }

    if (-not (Test-Path $keystore)) {
        New-Item -ItemType Directory -Path (Split-Path $keystore) -Force | Out-Null
        & $keytool.Source -genkeypair -noprompt -keystore $keystore `
            -storepass android -alias androiddebugkey -keypass android `
            -dname "CN=Android Debug,O=Android,C=US" -validity 10000 `
            -keyalg RSA -keysize 2048
        if ($LASTEXITCODE -ne 0) { throw "Creating the local debug signing key failed with exit code $LASTEXITCODE." }
    }

    & $zipalign -f 4 $unsignedApk $alignedApk
    if ($LASTEXITCODE -ne 0) { throw "APK alignment failed with exit code $LASTEXITCODE." }

    & $apksigner sign --ks $keystore --ks-pass pass:android --key-pass pass:android `
        --out $outputApk $alignedApk
    if ($LASTEXITCODE -ne 0) { throw "APK signing failed with exit code $LASTEXITCODE." }

    & $apksigner verify --verbose $outputApk
    if ($LASTEXITCODE -ne 0) { throw "APK signature verification failed with exit code $LASTEXITCODE." }

    Get-Item $outputApk | Select-Object FullName, Length
} finally {
    if (Test-Path $buildDir) {
        Remove-Item -LiteralPath $buildDir -Recurse -Force
    }
}
