# Installs orbix-core (oc) on Windows, or updates it, from the release
# service ORBIX_RELEASES_URL names (none is built in):
#
#   $env:ORBIX_RELEASES_URL = "https://<release service>"; irm "$env:ORBIX_RELEASES_URL/core/install.ps1" | iex
#
# Into %LOCALAPPDATA%\Programs\orbix-core (orbix-core.exe, Microsoft's
# ConPTY beside it), added to your PATH, with oc.exe linked to it only if no
# `oc` exists. An oc that is already there is swapped the planned way (oc
# update --from): running terminals keep running. No admin needed.
# OC_VERSION=0.2.0 picks a version; OC_INSTALL_DIR installs elsewhere.
#
# `-File install.ps1 <release zip> [session]` installs from a zip already
# here, checked by whoever put it here, and removes both files after
# (`oc machine add` from another machine does that).

# Its own scope: under `irm | iex` it would otherwise set the caller's variables.
& {
$zip, $session = $args
if ($session) { $env:OC_SESSION = $session }
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# throw, not exit: under `irm | iex`, exit would close the person's window.
function Fail($why) { throw "oc: $why" }

$releases = if ($env:ORBIX_RELEASES_URL) { $env:ORBIX_RELEASES_URL.TrimEnd("/") } else { "" }
$dir = if ($env:OC_INSTALL_DIR) { $env:OC_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA "Programs\orbix-core" }
$arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
if ($arch -ne "AMD64") { Fail "no build for $arch Windows yet (x64 only)" }
$target = "windows-x86_64"
# Windows' own tar opens zips; Git Bash's, often first on PATH, can't.
$tar = Join-Path $env:SystemRoot "System32\tar.exe"
if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue) -or -not (Test-Path $tar)) {
    Fail "needs curl.exe and tar.exe (Windows 10 1803 or newer)"
}

$tmp = Join-Path ([IO.Path]::GetTempPath()) "oc-install-$PID"
New-Item -ItemType Directory -Force $tmp | Out-Null
try {
  if ($zip) {
    Copy-Item $zip "$tmp\oc.zip"
  } else {
    if (-not $releases) { Fail "no release service: set ORBIX_RELEASES_URL to the service that publishes orbix-core releases" }
    $manifest = if ($env:OC_VERSION) { "$releases/core/$($env:OC_VERSION)/manifest.json" } else { "$releases/core/latest.json" }
    curl.exe -fsSL $manifest -o "$tmp\manifest.json"
    if ($LASTEXITCODE) { Fail "cannot reach $manifest" }
    $m = Get-Content -Raw "$tmp\manifest.json" | ConvertFrom-Json
    $t = $m.targets.$target
    if (-not $t.url -or -not $t.sha256) { Fail "no build for $target in $manifest" }

    # Tells the release server's download counter a new install from an
    # update; the file is the same either way. Only plain URLs on the release
    # server in use are marked: one with a query or fragment (a mirror's
    # signed URL) is fetched exactly as the manifest gives it.
    $src = if (Test-Path (Join-Path $dir "orbix-core.exe")) { "update" } else { "install" }
    $plain = $t.url.StartsWith("$releases/", [StringComparison]::Ordinal) -and $t.url.IndexOfAny([char[]]"?#") -lt 0
    $download = if ($plain) { "$($t.url)?src=$src" } else { $t.url }
    curl.exe -fsSL $download -o "$tmp\oc.zip"
    if ($LASTEXITCODE) { Fail "download failed: $($t.url)" }
    # .NET, not Get-FileHash: that one fails when PowerShell 7 starts 5.1.
    $stream = [IO.File]::OpenRead("$tmp\oc.zip")
    try { $got = -join ([Security.Cryptography.SHA256]::Create().ComputeHash($stream) | ForEach-Object { $_.ToString("x2") }) } finally { $stream.Close() }
    if ($got -ne $t.sha256) { Fail "the download is damaged (checksum mismatch); try again" }
  }
    New-Item -ItemType Directory -Force "$tmp\oc" | Out-Null
    & $tar -xf "$tmp\oc.zip" -C "$tmp\oc"
    $new = "$tmp\oc\orbix-core.exe"
    if ($LASTEXITCODE -or -not (Test-Path "$tmp\oc\conpty\conpty.dll")) { Fail "the download holds no complete oc" }
    $version = (& $new --version) -replace "^oc ", ""
    if ($LASTEXITCODE) { Fail "the downloaded oc does not run on this machine" }

    New-Item -ItemType Directory -Force $dir | Out-Null
    $exe = Join-Path $dir "orbix-core.exe"
    if (Test-Path $exe) {
        # Swapped the planned way, so its terminals keep running.
        & $exe update --from $new | Out-Null
        if ($LASTEXITCODE) { Fail "updating $exe failed (see above)" }
        Write-Host "oc updated to $version."
    } else {
        Copy-Item -Recurse -Force "$tmp\oc\orbix-core.exe", "$tmp\oc\conpty" $dir
        Write-Host "oc $version installed into $dir."
    }
    Copy-Item -Recurse -Force "$tmp\oc\THIRD-PARTY-NOTICES" $dir -ErrorAction SilentlyContinue
    if (-not (Get-Command oc -ErrorAction SilentlyContinue) -and -not (Test-Path (Join-Path $dir "oc.exe"))) {
        New-Item -ItemType HardLink -Path (Join-Path $dir "oc.exe") -Target $exe | Out-Null
    }

    # The raw user PATH, so %VARIABLES% in it stay unexpanded and keep their type.
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey("Environment", $true)
    $raw = [string]$key.GetValue("Path", "", [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
    $listed = $raw -split ";" | Where-Object { $_.Trim().TrimEnd("\") -ieq $dir.TrimEnd("\") }
    if (-not $listed) {
        $kind = if ($key.GetValueNames() -contains "Path") { $key.GetValueKind("Path") } else { [Microsoft.Win32.RegistryValueKind]::ExpandString }
        $key.SetValue("Path", $(if ($raw) { "$($raw.TrimEnd(';'));$dir" } else { $dir }), $kind)
        # Setting any user variable tells running programs the environment changed.
        [Environment]::SetEnvironmentVariable("OC_INSTALLING", "1", "User")
        [Environment]::SetEnvironmentVariable("OC_INSTALLING", $null, "User")
        Write-Host "Added $dir to your PATH: new terminals have oc."
    }
    $key.Close()
    if (($env:Path -split ";") -notcontains $dir) { $env:Path += ";$dir" }
    Write-Host "Agents: oc --skill. People: oc --help."
} finally {
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
    if ($zip) { Remove-Item -Force $zip, $PSCommandPath -ErrorAction SilentlyContinue }
}
} @args
