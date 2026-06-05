[README.md](https://github.com/user-attachments/files/28653859/README.md)
# Observatório de Feeds — Educação, Ambiente & Alentejo

Agregador automático de notícias e papers sobre alterações climáticas, sustentabilidade, escolas em Portugal e Alto Alentejo.

## O que faz

- **Página web** estática com os artigos mais recentes, organizada por tema
- **Digest diário** enviado por Gmail todos os dias às 08h00 (hora de Portugal)
- Tudo corre automaticamente via **GitHub Actions** — sem servidor, sem custo

---

## Instalação (passo a passo)

### 1. Criar o repositório no GitHub

1. Cria uma conta em [github.com](https://github.com) se não tiveres
2. Clica em **New repository**
3. Nome sugerido: `feed-digest`
4. Deixa como **Public** (necessário para GitHub Pages gratuito)
5. Clica em **Create repository**

### 2. Fazer upload dos ficheiros

Arrasta estes ficheiros para o repositório:
```
index.html
scripts/digest.py
.github/workflows/digest.yml
```

Ou usa o GitHub Desktop se preferires.

### 3. Criar uma App Password no Gmail

> ⚠️ Não uses a tua password normal — o Google exige uma App Password.

1. Vai a [myaccount.google.com/security](https://myaccount.google.com/security)
2. Em **Como inicias sessão no Google** → ativa **Verificação em dois passos**
3. Depois vai a **Palavras-passe de aplicações**
4. Cria uma palavra-passe para "Mail" + "Outro (nome personalizado)" → escreve `digest`
5. Copia a palavra-passe de 16 caracteres gerada

### 4. Configurar os Secrets no GitHub

No teu repositório: **Settings → Secrets and variables → Actions → New repository secret**

| Nome do Secret     | Valor                                          |
|--------------------|------------------------------------------------|
| `GMAIL_USER`       | o teu email Gmail (ex: `nome@gmail.com`)       |
| `GMAIL_APP_PASSWORD` | a App Password de 16 caracteres             |
| `DIGEST_TO`        | email(s) destinatário(s), separados por vírgula |
| `PAGE_URL`         | `https://SEU-UTILIZADOR.github.io/feed-digest/` |

### 5. Ativar o GitHub Pages

1. No repositório: **Settings → Pages**
2. Em **Source**: seleciona **Deploy from a branch**
3. Branch: `gh-pages` / pasta: `/ (root)`
4. Clica **Save**

Após o primeiro workflow correr, a página fica disponível em:
`https://SEU-UTILIZADOR.github.io/feed-digest/`

### 6. Testar manualmente

No repositório: **Actions → Digest Diário + Deploy Página → Run workflow**

---

## Personalizar

### Adicionar/remover feeds

Edita `scripts/digest.py` e `index.html` — em ambos há uma variável `TEMAS` com a lista de feeds. Adiciona ou remove entradas no formato:

```python
("Nome da fonte", "https://url-do-feed.com/rss"),
```

### Mudar o horário de envio

No ficheiro `.github/workflows/digest.yml`, altera a linha:
```yaml
- cron: '0 7 * * *'   # 07:00 UTC = 08:00 Portugal (inverno)
```
Usa [crontab.guru](https://crontab.guru) para gerar o cron que precisas.

### Mudar a frequência para semanal

```yaml
- cron: '0 7 * * 1'   # todas as segundas-feiras às 08:00
```

---

## Estrutura do projeto

```
feed-digest/
├── index.html                    # página web estática
├── scripts/
│   └── digest.py                 # script de email
└── .github/
    └── workflows/
        └── digest.yml            # automatização GitHub Actions
```

---

## Tecnologias usadas

- **GitHub Pages** — alojamento gratuito da página web
- **GitHub Actions** — execução automática diária
- **feedparser** — leitura de feeds RSS/Atom em Python
- **smtplib** — envio de email via Gmail (SMTP SSL)
- **allorigins.win** — proxy CORS para leitura de feeds no browser
