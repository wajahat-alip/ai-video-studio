<#
.SYNOPSIS
    1-Click Setup for AI Video Production Studio on Windows (PowerShell).
.DESCRIPTION
    Installs missing CLI tools (FFmpeg, yt-dlp, uv), creates .venv with Python video/audio packages + Earshot SFX CLI,
    downloads free CC0 fonts & Poly Haven 2K HDRIs, scaffolds Remotion + Cartoon Studio base engines,
    and installs curated upstream video skills into .agent\skills\.
#>

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "`n=== [1/5] Checking Core CLI Tools ===" -ForegroundColor Cyan
function Ensure-Cmd($name, $wingetId) {
    if (-not (Get-Command $name -ErrorAction SilentlyContinue)) {
        Write-Host "Installing $name via winget ($wingetId)..." -ForegroundColor Yellow
        winget install $wingetId --accept-source-agreements --accept-package-agreements --silent
    } else {
        Write-Host "OK: $name found." -ForegroundColor Green
    }
}

Ensure-Cmd "git" "Git.Git"
Ensure-Cmd "node" "OpenJS.NodeJS.LTS"
Ensure-Cmd "ffmpeg" "Gyan.FFmpeg"
Ensure-Cmd "yt-dlp" "yt-dlp.yt-dlp"

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "Installing uv..." -ForegroundColor Yellow
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
} else {
    Write-Host "OK: uv found." -ForegroundColor Green
}

# Refresh PATH for current session
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host "`n=== [2/5] Setting Up Python .venv + Earshot SFX CLI ===" -ForegroundColor Cyan
if (-not (Test-Path "$Root\.venv\Scripts\python.exe")) {
    uv venv "$Root\.venv" --python 3.11 --seed
}
uv pip install --python "$Root\.venv\Scripts\python.exe" -r "$Root\requirements.txt"
& "$Root\.venv\Scripts\pip.exe" install "earshot @ git+https://github.com/Leonxlnx/earshot"

Write-Host "`n=== [3/5] Downloading Free Fonts, CC0 HDRIs & MCprep ===" -ForegroundColor Cyan
$dirs = @(
    "shared-assets\fonts", "shared-assets\hdris", "shared-assets\sfx",
    "shared-assets\luts", "shared-assets\music", "shared-assets\brand",
    "shared-assets\voxel-assets", "engines\blender-addons", "projects"
)
foreach ($d in $dirs) { New-Item -ItemType Directory -Path (Join-Path $Root $d) -Force | Out-Null }

$fonts = @(
    @("NotoSansDevanagari-Bold.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf"),
    @("Khand-Bold.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/khand/Khand-Bold.ttf"),
    @("Poppins-ExtraBold.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-ExtraBold.ttf"),
    @("PressStart2P-Regular.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/PressStart2P-Regular.ttf"),
    @("Silkscreen-Bold.ttf", "https://raw.githubusercontent.com/google/fonts/main/ofl/silkscreen/Silkscreen-Bold.ttf")
)
foreach ($f in $fonts) {
    $dest = Join-Path "$Root\shared-assets\fonts" $f[0]
    if (-not (Test-Path $dest)) {
        Invoke-WebRequest -Uri $f[1] -OutFile $dest -UseBasicParsing -Headers @{"User-Agent"="VideoStudioSetup"}
    }
}

$hdris = @(
    @("dikhololo_night_2k.hdr", "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/dikhololo_night_2k.hdr"),
    @("venice_sunset_2k.hdr", "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/venice_sunset_2k.hdr")
)
foreach ($h in $hdris) {
    $dest = Join-Path "$Root\shared-assets\hdris" $h[0]
    if (-not (Test-Path $dest)) {
        Invoke-WebRequest -Uri $h[1] -OutFile $dest -UseBasicParsing -Headers @{"User-Agent"="VideoStudioSetup"}
    }
}

Write-Host "`n=== [4/5] Initializing Base Video Engines ===" -ForegroundColor Cyan
if (-not (Test-Path "$Root\engines\remotion-base\package.json")) {
    npx --yes create-video@latest --yes --blank --tailwind "$Root\engines\remotion-base"
    Push-Location "$Root\engines\remotion-base"
    npm install three @types/three @react-three/fiber @remotion/three @react-three/rapier gsap --legacy-peer-deps
    Pop-Location
}
if (-not (Test-Path "$Root\engines\cartoon-studio\package.json")) {
    git clone --depth 1 https://github.com/JohnHeibel/ClaudeAnimationBase "$Root\engines\cartoon-studio"
    Push-Location "$Root\engines\cartoon-studio"
    npm install
    Pop-Location
}

Write-Host "`n=== [5/5] Installing Curated Upstream Agent Skills ===" -ForegroundColor Cyan
$pkgs = @(
    "Leonxlnx/earshot",
    "JuneYaooo/rea-video",
    "heygen-com/hyperframes",
    "remotion-dev/skills",
    "iart-ai/tiktok-video-skills",
    "iart-ai/kinetic-typography-skills",
    "iart-ai/map-animation-skills",
    "cloudai-x/threejs-skills"
)
foreach ($p in $pkgs) {
    npx --yes skills add $p -a antigravity -y
}

# Consolidate .agents/skills -> .agent/skills (excluding non-core & duplicates)
if (Test-Path "$Root\.agents\skills") {
    $exclude = @("figma", "slideshow", "agent-wrapped", "reverse-any-video", "lower-thirds")
    Get-ChildItem "$Root\.agents\skills" -Directory | ForEach-Object {
        if ($exclude -notcontains $_.Name -and -not (Test-Path "$Root\.agent\skills\$($_.Name)")) {
            Move-Item $_.FullName -Destination "$Root\.agent\skills\$($_.Name)"
        }
    }
    Remove-Item "$Root\.agents" -Recurse -Force -ErrorAction SilentlyContinue
}

# Shallow-clone curated skill repos into _temp_install and extract only clean skill folders
$tmp = "$Root\_temp_install"
New-Item -ItemType Directory -Path $tmp -Force | Out-Null
$clones = @(
    @("ffmpeg-skill", "https://github.com/kajisho5/ffmpeg-skill"),
    @("remotion-ffmpeg-skill", "https://github.com/kajisho5/remotion-ffmpeg-skill"),
    @("lemo-opuscar", "https://github.com/lemomo-ai/lemo-opuscar"),
    @("motion-skills", "https://github.com/iart-ai/motion-skills"),
    @("video-shotcraft", "https://github.com/Vincentwei1021/video-shotcraft"),
    @("anything2explainer", "https://github.com/Vincentwei1021/anything2explainer"),
    @("blender-skills", "https://github.com/arjun988/blender-skills")
)
foreach ($c in $clones) {
    git clone --depth 1 $c[1] "$tmp\$($c[0])"
}
Copy-Item "$tmp\ffmpeg-skill\skills\ffmpeg-skill" "$Root\.agent\skills\ffmpeg-skill" -Recurse -Force
Copy-Item "$tmp\lemo-opuscar\plugin\skills\lemo-opuscar" "$Root\.agent\skills\lemo-opuscar" -Recurse -Force
foreach ($m in @("explainer-video","chart-animation","talking-head-b-roll","motion-art-direction","animation-principles","lower-thirds")) {
    Copy-Item "$tmp\motion-skills\skills\$m" "$Root\.agent\skills\$m" -Recurse -Force
}
New-Item -ItemType Directory -Path "$Root\.agent\skills\video-blender-3d\references" -Force | Out-Null
foreach ($b in @("blender-director","scene-assembly","camera-cinematography","lighting","materials","animation","rendering","compositing")) {
    $srcMd = "$tmp\blender-skills\.claude\skills\$b\SKILL.md"
    if (Test-Path $srcMd) { Copy-Item $srcMd "$Root\.agent\skills\video-blender-3d\references\$b.md" -Force }
}
foreach ($pair in @(
    @("remotion-ffmpeg-skill", @("SKILL.md","references","scripts","templates")),
    @("video-shotcraft", @("SKILL.md","references","shot-polish","template","agents")),
    @("anything2explainer", @("SKILL.md","reference","template"))
)) {
    $dst = "$Root\.agent\skills\$($pair[0])"
    New-Item -ItemType Directory -Path $dst -Force | Out-Null
    foreach ($sub in $pair[1]) {
        if (Test-Path "$tmp\$($pair[0])\$sub") { Copy-Item "$tmp\$($pair[0])\$sub" "$dst\" -Recurse -Force }
    }
}
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "`nSetup complete! Open this folder in your AI coding agent and start creating in projects/<slug>/." -ForegroundColor Green
