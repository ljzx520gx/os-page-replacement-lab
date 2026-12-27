$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$classes = Join-Path $root "build\classes"
$testClasses = Join-Path $root "build\test-classes"
New-Item -ItemType Directory -Force -Path $testClasses | Out-Null
& (Join-Path $root "build.ps1")
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
$tests = @(Get-ChildItem -LiteralPath (Join-Path $root "src\test\java") -Recurse -Filter "*.java" |
        ForEach-Object FullName)
& javac --release 17 -encoding UTF-8 -cp $classes -d $testClasses $tests
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
$cp = "$classes;$testClasses"
& java -ea "-Dfile.encoding=UTF-8" "-Dstdout.encoding=UTF-8" "-Dstderr.encoding=UTF-8" `
    -cp $cp edu.ysu.oslab.CoreSelfTest
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& java -ea "-Dfile.encoding=UTF-8" "-Dstdout.encoding=UTF-8" "-Dstderr.encoding=UTF-8" `
    -cp $cp edu.ysu.oslab.ThreadingSelfTest
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
