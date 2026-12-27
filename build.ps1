$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$classes = Join-Path $root "build\classes"
$dist = Join-Path $root "dist"
$sources = @(Get-ChildItem -LiteralPath (Join-Path $root "src\main\java") -Recurse -Filter "*.java" |
        ForEach-Object FullName)

Remove-Item -LiteralPath $classes -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $classes, $dist | Out-Null

& javac --release 17 -encoding UTF-8 -d $classes $sources
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

$jar = Join-Path $dist "PageLab.jar"
& jar --create --file $jar --main-class edu.ysu.oslab.Main -C $classes .
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
Write-Host "Build finished: $jar"
Write-Host "Run: java -jar `"$jar`""
