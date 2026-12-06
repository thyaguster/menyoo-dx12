param([Parameter(Mandatory=$true)][string]$PackageRoot,[Parameter(Mandatory=$true)][string]$WorkRoot)
$ErrorActionPreference='Stop'
$PackageRoot=[IO.Path]::GetFullPath($PackageRoot)
$fixture=Join-Path ([IO.Path]::GetFullPath($WorkRoot)) ('install-fixture-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path (Join-Path $fixture 'D3D12'),(Join-Path $fixture 'saves') -Force | Out-Null
'fixture engine; never run' | Set-Content -LiteralPath (Join-Path $fixture 'runner.exe')
'fixture D3D12; never loaded' | Set-Content -LiteralPath (Join-Path $fixture 'D3D12\D3D12Core.dll')
'third-party proxy fixture; never loaded' | Set-Content -LiteralPath (Join-Path $fixture 'dxgi.dll')
'save must remain unchanged' | Set-Content -LiteralPath (Join-Path $fixture 'saves\keep.dat')
$thirdPartyHash=(Get-FileHash (Join-Path $fixture 'dxgi.dll')).Hash
$saveHash=(Get-FileHash (Join-Path $fixture 'saves\keep.dat')).Hash
$script=Join-Path $PackageRoot 'scripts\install.ps1'
function Install-Fixture {
    & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $script -GameDir $fixture -SkipBuild
    if($LASTEXITCODE -ne 0){throw 'Fixture install failed.'}
}
Install-Fixture
if((Get-FileHash (Join-Path $fixture 'dxgi.dll')).Hash -ne (Get-FileHash (Join-Path $PackageRoot 'dxgi.dll')).Hash){throw 'Wrong DLL installed.'}
if((Get-FileHash (Join-Path $fixture 'dxgi.dll.bak')).Hash -ne $thirdPartyHash){throw 'Third-party proxy backup mismatch.'}
$stuff=Join-Path $fixture 'menyooStuff'
'custom config sentinel' | Set-Content -LiteralPath (Join-Path $stuff 'menyooConfig.ini')
'favourites sentinel' | Set-Content -LiteralPath (Join-Path $stuff 'MenuFavourites.tsv')
$configHash=(Get-FileHash (Join-Path $stuff 'menyooConfig.ini')).Hash
$favouritesHash=(Get-FileHash (Join-Path $stuff 'MenuFavourites.tsv')).Hash
$rvas=Get-Content (Join-Path $stuff 'rvas.json') -Raw | ConvertFrom-Json
$rvas.globals.PSObject.Properties.Remove('inv_pay_currency')
$rvas.globals.PSObject.Properties.Remove('current_character_idx')
$rvas.globals | Add-Member -NotePropertyName custom_fixture_offset -NotePropertyValue '0x1234'
$rvas | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $stuff 'rvas.json') -Encoding UTF8
Install-Fixture
$updated=Get-Content (Join-Path $stuff 'rvas.json') -Raw | ConvertFrom-Json
if($updated.globals.inv_pay_currency -ne '0x2ee6090' -or $updated.globals.current_character_idx -ne '0x98f78b4' -or $updated.globals.custom_fixture_offset -ne '0x1234'){throw 'Additive cash table update or custom offset preservation failed.'}
if((Get-FileHash (Join-Path $stuff 'menyooConfig.ini')).Hash -ne $configHash -or (Get-FileHash (Join-Path $stuff 'MenuFavourites.tsv')).Hash -ne $favouritesHash){throw 'User config/favourites changed.'}
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $script -GameDir $fixture -Uninstall
if($LASTEXITCODE -ne 0){throw 'Fixture uninstall failed.'}
if((Get-FileHash (Join-Path $fixture 'dxgi.dll')).Hash -ne $thirdPartyHash){throw 'Third-party proxy was not restored.'}
if((Get-FileHash (Join-Path $fixture 'saves\keep.dat')).Hash -ne $saveHash -or (Get-FileHash (Join-Path $stuff 'MenuFavourites.tsv')).Hash -ne $favouritesHash){throw 'Uninstall changed game saves or favourites.'}
Write-Output 'PASS: fresh install, third-party proxy backup/restore, upgrade preserving settings/favourites/custom offsets, additive cash keys, and uninstall retaining user data.'
Write-Output "Fixture retained for inspection: $fixture"
