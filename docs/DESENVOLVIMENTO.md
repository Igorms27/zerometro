# Desenvolvimento — Zerômetro

Guia técnico para entender a arquitetura do projeto, rodar os testes localmente, gerar o executável e adicionar novos jogos.

## Estrutura do código

- [`app/main.py`](../app/main.py): servidor HTTP local (`127.0.0.1`) com token por sessão + abertura da janela do Edge em modo app. Encerra automaticamente quando a janela fecha.
- [`app/readers/`](../app/readers/): um módulo por jogo. Tenta ler o save primeiro (`witcher3.py`, `botw.py`, `horizon_fw.py`, `talos2.py`, `rv_there_yet.py`, `stray.py`); se não houver leitor de save, usa as conquistas da Steam (`by_achievements.py` com o leitor genérico em `steam.py`).
- [`app/games.json`](../app/games.json): mapa de jogos calculados por conquistas da Steam (validado por `readers/gamedata.py`).
- [`app/report.py`](../app/report.py): gera o relatório `.zip` na Área de Trabalho (saves + conquistas anonimizados).
- [`app/updater.py`](../app/updater.py): autoatualizador com verificação SHA-256 e rollback automático em caso de falha na inicialização.
- [`app/web/index.html`](../app/web/index.html): interface web do aplicativo.
- [`scripts/build.ps1`](../scripts/build.ps1): gera `dist/Zerometro.exe` via PyInstaller.
- [`scripts/publicar.ps1`](../scripts/publicar.ps1): gera o executável, executa `--autoteste` e publica um release no GitHub.
- [`scripts/publicar-mapa.ps1`](../scripts/publicar-mapa.ps1): valida `app/games.json` e atualiza a tag `mapa` no GitHub sem precisar gerar novo `.exe`.

Dados locais do usuário ficam em `%APPDATA%\Zerometro` (biblioteca, configurações e logs).

## Rodando os testes localmente

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
```

Para gerar o executável (`dist/Zerometro.exe`):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build.ps1
```

## Como adicionar um jogo novo

1. Receba o arquivo `Zerometro-relatorio-<jogo>-<data>.zip` gerado pelo botão **Gerar relatório**.
2. **Se for possível ler o save:**
   - Crie `app/readers/<jogo>.py` expondo `ID`, `NAME`, `PLATFORM`, `LABELS` e `latest(cache)`.
   - Registre o leitor em `SAVE_READERS` dentro de `app/readers/__init__.py`.
   - Adicione testes unitários em `tests/`.
3. **Se for por conquistas da Steam:**
   - Adicione o jogo em `app/games.json` usando os dados de `steam/conquistas.json` do relatório.
   - Esse arquivo é baixado pelo app ao abrir, então ajustes de partes/horas chegam sem precisar de um `.exe` novo.
4. Atualize `APP_VERSION` em `app/main.py` (e o `CHANGELOG.md`), gere a tag `vX.Y.Z` ou rode `scripts\publicar.ps1`.
