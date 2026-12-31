$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:GIT_CONFIG_COUNT = '1'
$env:GIT_CONFIG_KEY_0 = 'safe.directory'
$env:GIT_CONFIG_VALUE_0 = $PSScriptRoot.Replace('\','/')
function Invoke-VerifiedCommand {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Invoke-VerifiedCommand winget @('install','--id','GitHub.cli','--exact','--source','winget')
    $env:Path += ";$env:ProgramFiles\GitHub CLI"
}
gh auth status --hostname github.com
if ($LASTEXITCODE -ne 0) {
    Invoke-VerifiedCommand gh @('auth','login','--hostname','github.com','--web','--git-protocol','https')
}
Invoke-VerifiedCommand python @('-m','unittest','-v')
if (git status --porcelain) { throw 'Review and commit local changes first' }
$owner = Invoke-VerifiedCommand gh @('api','user','--jq','.login')
$repo = "$owner/dex-paper-bot"
if ($owner -ne 'aleksstrochenov-cmd') { throw 'Sign in with the GitHub account used by monitor' }
if (-not ((git remote) -contains 'origin')) {
    $existing = gh repo view $repo --json isEmpty,visibility 2>$null
    if ($LASTEXITCODE -eq 0) {
        $info = $existing | ConvertFrom-Json
        if (-not $info.isEmpty -or $info.visibility -ne 'PUBLIC') { throw 'Expected an empty public repo' }
        Invoke-VerifiedCommand git @('remote','add','origin',"https://github.com/$repo.git")
    }
}
if ((git remote) -contains 'origin') {
    $url = git remote get-url origin
    if ($url -notin @("https://github.com/$repo.git","https://github.com/$repo","git@github.com:$repo.git")) { throw 'Unexpected origin' }
    Invoke-VerifiedCommand git @('push','origin','main')
} else {
    Invoke-VerifiedCommand gh @('repo','create',$repo,'--public','--source=.','--remote=origin','--push')
}
Start-Sleep -Seconds 8
Invoke-VerifiedCommand gh @('workflow','run','monitor.yml','--repo',$repo,'--ref','main')
Write-Output "https://github.com/$repo/actions"
