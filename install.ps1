<#
.SYNOPSIS
    Install or update the TeachSkills skills for Claude Code (Windows).

.DESCRIPTION
    For every skill in skills\ (a folder with a SKILL.md), or only the ones named:
      1. replaces the installed copy in the Claude Code skills folder with a fresh copy
         (without the developer files DESIGN.md and evals\, and without Python caches), plus
         the shared code listed in its shared.txt;
      2. creates your private files from the skill's templates in feedback\ if they are
         missing (it never overwrites them);
      3. writes local-config.json into the installed copy, with the paths to your private
         files and to this repository.
    Last, it checks that the skills' Python scripts can run: with uv, or else with a Python 3.9+
    that has the packages the scripts declare. It only reports; it installs no packages.
    Nothing is written into the repository. Run it again after every update of the repository.

.PARAMETER Skill
    Install only these skills (folder names under skills\). Default: all of them.

.PARAMETER PrivateDir
    Your private folder for preferences and feedback logs. Default: the folder recorded at
    the last install of any TeachSkills skill, else ~\.claude\teachskills. A Dropbox folder gives you a backup and
    the same files on every computer.

.PARAMETER SkillsDir
    Where Claude Code looks for personal skills. Default: ~\.claude\skills.

.PARAMETER Force
    Replace an installed skill of the same name even if it was not installed from TeachSkills.

.EXAMPLE
    .\install.ps1

.EXAMPLE
    .\install.ps1 -Skill course-quiz -PrivateDir "$env:USERPROFILE\Dropbox\TeachSkills-private"
#>
[CmdletBinding()]
param(
    [string[]]$Skill,
    [string]$PrivateDir,
    [string]$SkillsDir = (Join-Path $HOME '.claude\skills'),
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot
$marker = 'TeachSkills'
$devOnly = @('DESIGN.md', 'evals')                    # in the repository, not installed
$utf8 = New-Object System.Text.UTF8Encoding $false   # no BOM: Python's json rejects one

function Resolve-FullPath([string]$path) {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($path)
}

function Read-Config([string]$path) {
    if (Test-Path -LiteralPath $path) {
        try { return [System.IO.File]::ReadAllText($path) | ConvertFrom-Json } catch { }
    }
    return $null
}

function Get-SkillVersion([string]$dir) {
    $log = Join-Path $dir 'CHANGELOG.md'
    if (Test-Path -LiteralPath $log) {
        foreach ($line in [System.IO.File]::ReadAllLines($log)) {
            if ($line -match '^##\s+\[?(\d+\.\d+\.\d+)') { return $Matches[1] }
        }
    }
    return 'unknown'
}

function Get-RepoCommit {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { return $null }
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'   # git writes to stderr in a repo without commits
    try {
        $commit = git -C $repo rev-parse --short HEAD 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $commit) { return $null }
        $changes = git -C $repo status --porcelain 2>$null
        if ($changes) { $commit = "$commit+uncommitted" }
        return $commit
    } finally {
        $ErrorActionPreference = $previous
    }
}

function Get-ScriptPackages($skillDirs) {
    # The packages the skills' Python scripts declare in their '# /// script' blocks (PEP 723).
    $packages = @()
    foreach ($dir in $skillDirs) {
        foreach ($file in Get-ChildItem -LiteralPath $dir.FullName -Recurse -File -Filter '*.py') {
            $text = [System.IO.File]::ReadAllText($file.FullName)
            $block = [regex]::Match($text, '(?ms)^# /// script\s*$(.*?)^# ///\s*$')
            if (-not $block.Success) { continue }
            $list = [regex]::Match($block.Groups[1].Value, '(?s)dependencies\s*=\s*\[(.*?)\]')
            if (-not $list.Success) { continue }
            foreach ($m in [regex]::Matches($list.Groups[1].Value, '"([^"]+)"')) {
                $name = [regex]::Match($m.Groups[1].Value, '^[A-Za-z0-9][A-Za-z0-9._-]*').Value.ToLower()
                if ($name -and $packages -notcontains $name) { $packages += $name }
            }
        }
    }
    return ,$packages
}

function Show-ScriptRuntime([string[]]$packages) {
    # Reports how the skills' scripts will run. Installs nothing.
    # $probe prints a Python's version, then which of the packages given as arguments it lacks.
    $probe = @'
import sys,importlib.metadata as m;h={(d.metadata['Name'] or '').lower().replace('_','-').replace('.','-') for d in m.distributions()};print('%d.%d'%sys.version_info[:2]);print(' '.join(n for n in sys.argv[1:] if n.replace('_','-').replace('.','-') not in h))
'@
    Write-Host ''
    Write-Host "Running the skills' scripts:"
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'   # probing writes to stderr when a Python is missing
    try {
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            $version = ((& uv --version 2>$null) -split '\s+')[1]
            Write-Host "  uv $version found: the scripts run with 'uv run', which provides what they need."
            return
        }
        foreach ($candidate in @('python', 'python3', 'py')) {
            if (-not (Get-Command $candidate -ErrorAction SilentlyContinue)) { continue }
            $launcher = @()
            if ($candidate -eq 'py') { $launcher = @('-3') }
            $out = @(& $candidate @launcher -c $probe @packages 2>$null)
            if ($LASTEXITCODE -ne 0 -or $out.Count -lt 1) { continue }   # e.g. the Microsoft Store stub
            $version = "$($out[0])".Trim()
            $missing = if ($out.Count -gt 1) { "$($out[1])".Trim() } else { '' }
            $parsed = "$version.0" -as [version]
            if (-not $parsed) { continue }
            if ($parsed -lt [version]'3.9.0') {
                Write-Host "  uv not found, and $candidate is Python $version; the scripts need 3.9 or newer."
                continue
            }
            $exe = (Get-Command $candidate).Source
            Write-Host "  uv not found. The scripts will run with Python $version ($exe)."
            if ($missing) {
                $pip = (@($candidate) + $launcher + @('-m', 'pip', 'install', $missing)) -join ' '
                Write-Host "  It lacks: $missing. Install uv (https://docs.astral.sh/uv/getting-started/installation/),"
                Write-Host "  or run: $pip"
            } else {
                Write-Host '  It has everything they need. (uv is still recommended: https://docs.astral.sh/uv/)'
            }
            return
        }
        Write-Host '  Neither uv nor Python 3.9+ was found. Install uv, which can also install Python:'
        Write-Host '  https://docs.astral.sh/uv/getting-started/installation/'
    } finally {
        $ErrorActionPreference = $previous
    }
}

$skillsRoot = Join-Path $repo 'skills'
$folders = @(Get-ChildItem -LiteralPath $skillsRoot -Directory | Sort-Object Name)
$ready = @($folders | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') })
$planned = @($folders | Where-Object { -not (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md')) })

if ($Skill) {
    $unknown = @($Skill | Where-Object { $ready.Name -notcontains $_ })
    if ($unknown.Count) { throw "Not an installable skill in ${skillsRoot}: $($unknown -join ', ')" }
    $ready = @($ready | Where-Object { $Skill -contains $_.Name })
}

$SkillsDir = Resolve-FullPath $SkillsDir
if (-not $PrivateDir) {
    # the folder recorded at the last install: the skills being installed first, then any other
    # TeachSkills skill already installed, so that a new skill shares their private folder
    $names = @($ready | ForEach-Object { $_.Name })
    if (Test-Path -LiteralPath $SkillsDir) {
        $names += @(Get-ChildItem -LiteralPath $SkillsDir -Directory | ForEach-Object { $_.Name })
    }
    foreach ($name in $names) {
        $cfg = Read-Config (Join-Path (Join-Path $SkillsDir $name) 'local-config.json')
        if ($cfg -and $cfg.installed_by -eq $marker -and $cfg.private_dir) {
            $PrivateDir = $cfg.private_dir
            break
        }
    }
}
if (-not $PrivateDir) { $PrivateDir = Join-Path $HOME '.claude\teachskills' }
$PrivateDir = Resolve-FullPath $PrivateDir
$commit = Get-RepoCommit

Write-Host "TeachSkills: installing from $repo"
Write-Host "  skills folder:  $SkillsDir"
Write-Host "  private folder: $PrivateDir"
Write-Host ''

$installed = 0
$installedDirs = @()
foreach ($s in $ready) {
    $name = $s.Name
    $target = Join-Path $SkillsDir $name
    if (Test-Path -LiteralPath $target) {
        $old = Read-Config (Join-Path $target 'local-config.json')
        if (-not ($old -and $old.installed_by -eq $marker) -and -not $Force) {
            Write-Warning "$target exists but was not installed from TeachSkills. Skipped; use -Force to replace it."
            continue
        }
        Remove-Item -LiteralPath $target -Recurse -Force
    }

    # 1. A fresh copy, without the developer files and Python caches, plus its shared code.
    New-Item -ItemType Directory -Path $target -Force | Out-Null
    Get-ChildItem -LiteralPath $s.FullName -Force | Where-Object { $devOnly -notcontains $_.Name } |
        Copy-Item -Destination $target -Recurse -Force
    Get-ChildItem -LiteralPath $target -Recurse -Force -Directory -Filter '__pycache__' |
        Remove-Item -Recurse -Force
    $manifest = Join-Path $s.FullName 'shared.txt'
    if (Test-Path -LiteralPath $manifest) {
        foreach ($line in [System.IO.File]::ReadAllLines($manifest)) {
            $item = $line.Trim()
            if (-not $item -or $item.StartsWith('#')) { continue }
            $source = Join-Path (Join-Path $repo 'shared') $item
            if (-not (Test-Path -LiteralPath $source)) { throw "$name\shared.txt lists '$item', which is not in shared\." }
            $dest = Join-Path (Join-Path $target 'shared') $item
            New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
            Copy-Item -LiteralPath $source -Destination $dest -Recurse -Force
        }
    }

    # 2. The private files, from the templates, only if they are missing.
    $privateSkill = Join-Path $PrivateDir $name
    $paths = @{}
    $notes = @()
    $templates = Join-Path $s.FullName 'feedback'
    if (Test-Path -LiteralPath $templates) {
        foreach ($t in Get-ChildItem -LiteralPath $templates -Filter '*.template.md') {
            $file = $t.Name -replace '\.template\.md$', '.md'
            $dest = Join-Path $privateSkill $file
            if (Test-Path -LiteralPath $dest) {
                $notes += "  kept    $dest"
            } else {
                New-Item -ItemType Directory -Path $privateSkill -Force | Out-Null
                Copy-Item -LiteralPath $t.FullName -Destination $dest
                $notes += "  created $dest (from the template)"
            }
            $paths[$file] = $dest
        }
    }

    # 3. local-config.json: where the installed skill finds the private files and the repo.
    $config = [ordered]@{
        installed_by = $marker
        skill        = $name
        version      = Get-SkillVersion $s.FullName
        repo         = $repo
        commit       = $commit
        installed_at = (Get-Date -Format 's')
        private_dir  = $PrivateDir
        preferences  = $paths['preferences.md']
        feedback_log = $paths['feedback-log.md']
    }
    $json = $config | ConvertTo-Json
    [System.IO.File]::WriteAllText((Join-Path $target 'local-config.json'), $json, $utf8)

    $from = if ($commit) { "commit $commit" } else { 'no commit yet' }
    Write-Host "$name $($config.version) ($from) -> $target"
    $notes | ForEach-Object { Write-Host $_ }
    $installed++
    $installedDirs += $s
}

if ($planned.Count) {
    Write-Host ''
    Write-Host "Planned, not installable yet (no SKILL.md): $($planned.Name -join ', ')"
}
if ($installed) { Show-ScriptRuntime (Get-ScriptPackages $installedDirs) }
Write-Host ''
Write-Host "Installed $installed skill(s). Start a new Claude Code session to use them."
