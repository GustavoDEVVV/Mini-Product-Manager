# Mini Product Manager

API em Flask + frontend em HTML/CSS/JS para cadastrar, listar e atualizar produtos.

## Estrutura

```
app.py            → API Flask (/api/produtos)
produto.py        → classes Produto e ProdutoFisico
requirements.txt
public/           → index.html, style.css, script.js (servidos pela CDN da Vercel)
```

## Rodar localmente

```bash
pip install -r requirements.txt
python app.py
```

Abra http://127.0.0.1:5000. Sem variáveis de ambiente, os dados ficam em `dados.json`.

## Publicar na Vercel

1. Suba o projeto para um repositório no GitHub.
2. Na Vercel: **Add New → Project**, importe o repositório e clique em **Deploy**.
3. No projeto, abra **Storage** (ou **Settings → Integrations**), adicione **Upstash for Redis**
   e conecte ao projeto. A Vercel cria `KV_REST_API_URL` e `KV_REST_API_TOKEN` sozinha.
4. Faça um **Redeploy** para as variáveis valerem.

O `app.py` usa o Redis quando encontra essas variáveis (ou `UPSTASH_REDIS_REST_URL` /
`UPSTASH_REDIS_REST_TOKEN`) e o arquivo `dados.json` quando não encontra.

Para testar o Redis na sua máquina, copie as duas variáveis do painel da Vercel e defina-as
no terminal antes de rodar `python app.py`.
