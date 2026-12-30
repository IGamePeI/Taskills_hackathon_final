$ErrorActionPreference = 'Stop'

# запускаем команды из каталога скрипта, чтобы compose нашёл проект
Set-Location -LiteralPath $PSScriptRoot

docker compose down
if ($LASTEXITCODE -ne 0) {
  exit $LASTEXITCODE
}

$composeConfigJson = docker compose config --format json
if ($LASTEXITCODE -ne 0) {
  exit $LASTEXITCODE
}

$composeConfig = $composeConfigJson | ConvertFrom-Json
$volumeName = "$($composeConfig.name)_postgresdata"
$volumeExists = docker volume ls --quiet --filter "name=^${volumeName}$"

if ($volumeExists) {
  Write-Host "Удаляем том базы данных: $volumeName"
  docker volume rm $volumeName
  if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
  }
}

# up пересоздаёт контейнеры и запускает db-seed с чистой базой
docker compose up -d --build
exit $LASTEXITCODE
