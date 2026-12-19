# Mini Product Manager

Site para cadastrar, listar e atualizar produtos. Os dados ficam salvos no
**navegador** de quem usa (localStorage), então não precisa de servidor nem banco de dados.

## Estrutura

```
public/        → o site (index.html, style.css, script.js)
vercel.json    → diz à Vercel para publicar a pasta public/
backend/       → versão em Python (produto.py, app.py com API Flask). Não é usada pelo site
```

## Ver no seu computador

Abra o `public/index.html` no navegador, ou rode um servidor local:

```bash
python -m http.server 8000 -d public
```

e acesse http://localhost:8000.

## Publicar na Vercel

1. Suba o projeto para um repositório no GitHub.
2. Na Vercel: **Add New → Project**, importe o repositório e clique em **Deploy**.

Não há variáveis de ambiente nem banco para configurar.

## Como funcionam os dados

- Na primeira visita, o site carrega 4 produtos de exemplo.
- Tudo que a pessoa cadastra ou atualiza fica salvo só no navegador dela.
  Em outro aparelho, ou depois de limpar os dados do navegador, a lista volta aos exemplos.
- O link "Restaurar exemplos", no rodapé, volta a lista ao estado inicial.
- Se o navegador bloquear o localStorage (alguns modos privados), o site avisa e funciona
  só até a página ser fechada.

## Pasta backend/

Guarda `produto.py` (as classes Produto e ProdutoFisico) e uma API Flask
(`pip install -r requirements.txt`, depois `python app.py`). Ela salva em `dados.json`
ou em Redis (Upstash), mas o site atual não conversa com ela.
