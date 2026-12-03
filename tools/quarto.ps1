# Run Quarto from the mb-book conda env on Windows.
#
# The conda-forge quarto package (1.9.38) looks for its bundled tools in
# Library\bin\tools\x86_64\ and its resources in Library\share\, but conda installs
# them in Library\bin\ and Library\share\quarto\. These variables point Quarto at
# the right files. Not needed on Linux/GitHub Actions (use quarto-dev/quarto-actions).
#
# Usage (from PowerShell):  .\site\tools\quarto.ps1 render site
#                           .\site\tools\quarto.ps1 preview site

$E = Join-Path $env:LOCALAPPDATA "miniconda3\envs\mb-book"
$B = Join-Path $E "Library\bin"

$env:QUARTO_DENO       = Join-Path $B "deno.exe"
$env:QUARTO_SHARE_PATH = Join-Path $E "Library\share\quarto"
$env:QUARTO_DART_SASS  = Join-Path $B "sass.exe"
$env:QUARTO_PANDOC     = Join-Path $B "pandoc.exe"
$env:QUARTO_ESBUILD    = Join-Path $B "esbuild.exe"
$env:QUARTO_TYPST      = Join-Path $B "typst.exe"
$env:QUARTO_PYTHON     = Join-Path $E "python.exe"
$env:PATH = "$E;$E\Scripts;$B;" + $env:PATH

& (Join-Path $B "quarto.cmd") @args
exit $LASTEXITCODE
