# =============================================================================
# atualizar-site.ps1 - Sitio de la Biblia Reina-Valera 1909 (09/12/2026)
# Rode como usuário comum, na raiz desta pasta:
#   powershell -ExecutionPolicy Bypass -File atualizar-site.ps1
# Gera as páginas, confere tudo, testa no Edge (prints em _docs\prints) e faz o zip em _docs\.
# Nada vai para o servidor. Não fecha nenhum programa: o teste fecha só o Edge que ele mesmo abriu.
# =============================================================================
$ErrorActionPreference = "Stop"
$Raiz = $PSScriptRoot

function Falhou([string]$passo) {
    Write-Host ""; Write-Host "PAROU no passo: $passo" -ForegroundColor Red
    Write-Host "Nada foi enviado ao servidor. Mande um print desta tela ao Kiro Crew." -ForegroundColor Red
    Read-Host "Pressione ENTER para fechar"; exit 1
}
function Passo([string]$t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }

if (-not (Get-Command wsl -ErrorAction SilentlyContinue)) { Falhou "0. WSL não encontrado" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Falhou "0. Node.js não encontrado" }

Passo "1. Gerando as páginas do site"
wsl --cd "$Raiz" -e python3 -B scripts/gerar_site.py
if ($LASTEXITCODE -ne 0) { Falhou "1. gerar o site" }

Passo "2. Conferindo o site (versículos, links, palavras proibidas, HTML)"
wsl --cd "$Raiz" -e python3 -B scripts/verificar_site.py
if ($LASTEXITCODE -ne 0) { Falhou "2. conferência do site" }

Passo "3. Teste no navegador (Edge próprio do teste, servidor 127.0.0.1) e prints"
Push-Location $Raiz
node scripts\teste_navegador.js
$r = $LASTEXITCODE
Pop-Location
if ($r -ne 0) { Falhou "3. teste no navegador" }

Passo "4. Fazendo o zip"
wsl --cd "$Raiz" -e python3 -B scripts/fazer_zip.py
if ($LASTEXITCODE -ne 0) { Falhou "4. zip" }

Write-Host ""
Write-Host "PRONTO. Zip em: $Raiz\_docs" -ForegroundColor Green
Write-Host "Para publicar: no cPanel, public_html > Carregar o zip > Extrair em public_html > Apagar o zip." -ForegroundColor Green
Read-Host "Pressione ENTER para fechar"
