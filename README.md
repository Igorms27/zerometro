# Zerômetro

[![CI](https://github.com/Igorms27/zerometro/actions/workflows/ci.yml/badge.svg)](https://github.com/Igorms27/zerometro/actions/workflows/ci.yml)
[![Última versão](https://img.shields.io/github/v/release/Igorms27/zerometro?label=download)](https://github.com/Igorms27/zerometro/releases/latest)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)

**Quanto falta para zerar o seu jogo?**  
O **Zerômetro** é um aplicativo leve para Windows que lê os saves diretamente do seu PC e mostra a porcentagem da história principal concluída, com cada DLC separada.

---

## Baixar e usar

1. Baixe **[Zerometro.exe](https://github.com/Igorms27/zerometro/releases/latest/download/Zerometro.exe)**.
2. Abra o arquivo — não precisa instalar nada.

> **Aviso do Windows Defender:** se aparecer *"O Windows protegeu o computador"*, clique em **Mais informações** e depois em **Executar assim mesmo**. O aviso ocorre apenas porque o executável não possui assinatura digital paga.

---

## Jogos suportados

### Leitura direta de save

| Jogo | O que é medido |
|---|---|
| **The Witcher 3** | História principal, *Hearts of Stone* e *Blood and Wine* |
| **Zelda: Breath of the Wild** *(Savage Wind Recomp)* | História principal e *A Balada dos Campeões* |
| **Horizon Forbidden West** | História principal e *Burning Shores* |
| **The Talos Principle 2** | História principal, área por área |
| **RV There Yet?** | *Mabutts Valley*, *Mt. Yurbuttsk* e *St. Büttin Bay* |
| **Stray** | História principal, capítulo por capítulo (12 capítulos) |

### Leitura por conquistas (Steam)

Se não houver leitor de save específico para um jogo da Steam conhecido pelo app, o Zerômetro calcula o progresso automaticamente pelas suas conquistas (configuradas em [`app/games.json`](app/games.json)).

---

## Seu jogo não aparece?

1. No fim da janela do app, clique em **Gerar relatório** e escolha o jogo.
2. Um arquivo `.zip` será salvo na sua **Área de Trabalho**.
3. Envie esse arquivo abrindo uma **[solicitação de novo jogo](https://github.com/Igorms27/zerometro/issues/new/choose)** ou para quem compartilhou o app com você.

---

## Atualizações e privacidade

- **Atualização automática:** ao abrir, o app verifica se há uma versão nova no GitHub, baixa em segundo plano e avisa quando estiver pronta para reiniciar.
- **100% local:** seus saves nunca saem do seu computador.
- **Uso de internet:** o app acessa apenas o GitHub para (1) verificar atualizações e (2) baixar a lista atualizada de jogos por conquistas (`games.json`, apenas dados). Para desativar o download da lista, crie `%APPDATA%\Zerometro\settings.json` com:
  ```json
  {"baixar_mapa": false}
  ```

---

## Desenvolvimento

Quer entender a arquitetura, rodar os testes ou adicionar suporte a um jogo novo? Veja o guia em [`docs/DESENVOLVIMENTO.md`](docs/DESENVOLVIMENTO.md).

```powershell
# Instalar dependências de desenvolvimento e rodar os testes
pip install -r requirements-dev.txt
python -m pytest -q
```

### Estrutura do repositório

```text
├── app/                # Código-fonte do app (servidor local, leitores de save e interface web)
├── docs/               # Documentação técnica e guias de contribuição
├── scripts/            # Scripts de build (.exe) e publicação de releases/mapa
├── tests/              # Suíte de testes automatizados (pytest)
├── pyproject.toml      # Metadados do projeto e configuração de ferramentas
└── requirements*.txt   # Dependências de build e desenvolvimento
```

## Licença

Distribuído sob a licença [MIT](LICENSE).
