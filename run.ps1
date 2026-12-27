$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$jar = Join-Path $root "dist\PageLab.jar"
if (-not (Test-Path -LiteralPath $jar)) {
    & (Join-Path $root "build.ps1")
}
& java -jar $jar
