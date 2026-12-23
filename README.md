# Mini Product Manager

Gerenciador de produtos (MiniPM) para cadastrar, listar e atualizar preço e estoque, com resumo do catálogo em tempo real — direto no navegador, sem servidor e sem banco de dados, projeto feito com intuito de aprender mais sobre APIs.

---

## Descrição

O Mini Product Manager é uma aplicação web para controle simples de catálogo: o usuário cadastra produtos comuns ou físicos (com peso), acompanha preço e estoque em cartões, filtra a lista por tipo e atualiza valores em segundos através de um modal de edição.

A página inicial resume o catálogo automaticamente: valor total em estoque, quantidade de produtos e itens, produto mais caro, preço médio, gráfico de barras com os preços dos últimos produtos e alerta de estoque baixo (5 unidades ou menos).

O projeto nasceu como um desafio de programação orientada a objetos em Python — as classes `Produto` e `ProdutoFisico`, com validações nos setters — e evoluiu para uma interface web completa. Hoje o site roda 100% no navegador, salvando os dados no `localStorage`, e o repositório também guarda a versão em Python: um programa de terminal e uma API Flask com as mesmas regras de validação.

---

## Demonstração

- Repositório: https://github.com/GustavoDEVVV/Mini-Product-Manager
- Site: https://mini-product-manager-pearl.vercel.app/

---

## Tecnologias

### Front-end

- HTML5 semântico
- CSS puro (variáveis CSS, layout responsivo)
- JavaScript puro (sem framework e sem build)
- Google Fonts (Urbanist)

### Back-end (versão em Python, não usada pelo site atual)

- Python
- Flask 3+ (API REST em `backend/app.py`)
- Programa de terminal em `backend/main.py`

### Persistência

- Site: `localStorage` do navegador (chave `mini-product-manager:produtos:v2`)
- API Flask local: arquivo `backend/dados.json`
- API Flask na nuvem: Redis (Upstash) via API REST, sem dependências extras

### Infraestrutura

- Git / GitHub
- Vercel (deploy do site estático, pasta `public/`)

---

## Arquitetura

O projeto tem duas frentes independentes que compartilham as mesmas regras de validação:

**Site (o que está publicado):**

```
Usuário
  ↓
Frontend (HTML/CSS/JS puro, pasta public/, hospedado na Vercel)
  ↓
localStorage do navegador
```

**Versão em Python (pasta `backend/`, não conectada ao site):**

```
Terminal (main.py)          Cliente HTTP
  ↓                           ↓
Classes Produto /        API Flask (app.py)
ProdutoFisico                 ↓
(produto.py)             dados.json (local) ou Redis/Upstash (nuvem)
```

No site, toda a lógica — validação, armazenamento e renderização — roda no navegador. Se o navegador bloquear o `localStorage` (alguns modos privados), o site avisa e mantém os dados só em memória até a página ser fechada.

---

## Estrutura de Pastas

```
Mini-Product-Manager/
│
├── public/                 O site publicado
│   ├── index.html          Estrutura da página (hero, resumo, lista, cadastro e modal)
│   ├── style.css           Estilos e responsividade
│   └── script.js           Validações, localStorage, renderização e eventos
│
├── backend/                Versão em Python (não usada pelo site)
│   ├── produto.py          Classes Produto e ProdutoFisico, com validações
│   ├── main.py             Programa de terminal (cadastrar, listar, atualizar preço)
│   ├── app.py              API Flask (listar, cadastrar e atualizar produtos)
│   └── requirements.txt    Dependências da API (Flask)
│
├── vercel.json             Diz à Vercel para publicar a pasta public/
├── .vercelignore           Exclui a pasta backend/ do deploy
├── .gitignore
└── README.md
```

---

## Pré-requisitos

**Para o site:**

- Um navegador moderno (nada para instalar)

**Para a versão em Python:**

- Python 3.11+
- Flask 3+ (apenas para a API)

---

## Instalação

```bash
git clone https://github.com/GustavoDEVVV/Mini-Product-Manager.git
cd Mini-Product-Manager
```

Para a API Flask:

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## Variáveis de Ambiente

O site não utiliza variáveis de ambiente. As variáveis abaixo são opcionais e servem apenas para a API Flask usar Redis (Upstash) em vez do arquivo local:

| Variável | Descrição |
| --- | --- |
| `KV_REST_API_URL` | URL REST do Redis criado pela integração da Vercel |
| `KV_REST_API_TOKEN` | Token de acesso desse Redis |
| `UPSTASH_REDIS_REST_URL` | URL REST de um banco Upstash próprio (alternativa) |
| `UPSTASH_REDIS_REST_TOKEN` | Token de acesso desse banco (alternativa) |

Sem nenhuma delas, a API salva os produtos em `backend/dados.json`.

---

## Como Executar

**Site:**

Abra o `public/index.html` no navegador, ou rode um servidor local:

```bash
python -m http.server 8000 -d public
```

Depois acesse `http://localhost:8000`.

**Programa de terminal (Python):**

```bash
cd backend
python main.py
```

**API Flask:**

```bash
cd backend
python app.py
```

A API roda em `http://127.0.0.1:5000`.

---

## Rotas da API

Rotas da API Flask (`backend/app.py`). O site atual não consome esta API — ela é a versão em Python do mesmo sistema.

### `GET /api/produtos`

Lista todos os produtos cadastrados.

**Response:**

```json
[
  { "id": 1, "tipo": "comum", "nome": "Teclado", "preco": 250.0, "estoque": 10 },
  { "id": 2, "tipo": "fisico", "nome": "Notebook", "preco": 3500.0, "estoque": 5, "peso": 2.5 }
]
```

### `POST /api/produtos`

Cadastra um novo produto. Para produtos físicos, envie `"tipo": "fisico"` e o campo `peso` (kg).

**Request:**

```json
{
  "tipo": "fisico",
  "nome": "Notebook",
  "preco": 3500.0,
  "estoque": 5,
  "peso": 2.5
}
```

**Response:** `201` com o produto criado, incluindo o `id` gerado.

### `PATCH /api/produtos/<id>`

Atualiza o preço e/ou o estoque de um produto existente. Envie apenas o campo que deseja alterar.

**Request:**

```json
{
  "preco": 299.9
}
```

**Response:** o produto atualizado. Retorna `404` se o produto não existir e `400` se nenhum campo for enviado ou se algum valor for inválido — nesse caso, nenhuma alteração parcial é salva.

### Validações (site, terminal e API)

As mesmas regras valem nas três frentes:

- Nome obrigatório, com no máximo 80 caracteres
- Preço maior que zero
- Estoque inteiro e não negativo
- Peso maior que zero (produtos físicos)

---

## Persistência de Dados

**No site**, os produtos ficam no `localStorage` do navegador, na chave `mini-product-manager:produtos:v2`, como uma lista de registros:

```json
[
  { "id": 1, "tipo": "comum", "nome": "Teclado", "preco": 250, "estoque": 10 },
  { "id": 2, "tipo": "fisico", "nome": "Notebook", "preco": 3500, "estoque": 5, "peso": 2.5 }
]
```

Na primeira visita a lista começa vazia. Tudo que a pessoa cadastra ou atualiza fica salvo só no navegador dela: em outro aparelho, ou depois de limpar os dados do navegador, a lista volta ao estado inicial. Registros inválidos encontrados no armazenamento são ignorados na leitura.

**Na API Flask**, os mesmos registros são salvos em `backend/dados.json` (local, com escrita atômica via arquivo temporário) ou em uma chave Redis `mini-product-manager:produtos` (Upstash), quando as variáveis de ambiente estão configuradas.

---

## Fluxo do Sistema

```
Usuário acessa o MiniPM
  ↓
Vê o resumo do catálogo (valor total, itens, preço médio, estoque baixo)
  ↓
Cadastra um produto (nome, preço, estoque e, se físico, peso)
  ↓
Produto é validado e salvo no localStorage
  ↓
Lista e resumo são atualizados na hora
  ↓
Filtra por tipo: todos, comuns ou físicos
  ↓
Clica em "Atualizar" e ajusta preço ou estoque no modal
  ↓
Alteração é validada, salva e refletida em toda a página
```

---

## Funcionalidades

- Cadastro de produtos comuns e físicos (com peso em kg), com prévia do valor total em estoque enquanto digita
- Lista de produtos em cartões, com filtro por tipo (todos, comuns, físicos)
- Atualização de preço e estoque em modal, sem recarregar a página
- Resumo do catálogo em tempo real: valor total em estoque, quantidade de produtos e itens, produtos físicos e itens com estoque baixo
- Destaques automáticos: produto mais caro, preço médio e gráfico de barras com os preços dos últimos 8 produtos
- Alerta visual de estoque baixo (5 unidades ou menos)
- Validações completas com mensagens de erro claras (nome, preço, estoque e peso)
- Formatação de valores em Real (R$) e números no padrão pt-BR
- Indicador de status do armazenamento e aviso quando o `localStorage` está bloqueado
- Feedback visual com toast a cada cadastro ou atualização
- Acessibilidade: link "pular para os produtos", foco visível, `aria-labels`, regiões `aria-live` e suporte a redução de movimento
- Versão em Python com as mesmas regras: classes com herança (`ProdutoFisico` estende `Produto`), programa de terminal e API REST em Flask

---

## Roadmap

- [ ] Excluir produtos da lista
- [ ] Busca e ordenação (por nome, preço ou estoque)
- [ ] Conectar o site à API Flask, com dados compartilhados entre dispositivos
- [ ] Autenticação de usuários na API
- [ ] Testes automatizados (front-end e back-end)

---

## Segurança

- Nenhum dado sai do navegador no site atual: tudo fica no `localStorage` de quem usa
- Validação de todos os campos antes de salvar, no site e na API, sem gravar alterações parciais
- Textos inseridos pelo usuário são renderizados com `textContent`, sem injeção de HTML
- Arquivos sensíveis fora do Git: `.env`, `dados.json` e `__pycache__/` estão no `.gitignore`
- Tokens do Redis lidos apenas de variáveis de ambiente, nunca escritos no código
- A API Flask ainda não possui autenticação — não a exponha publicamente sem adicionar uma camada de acesso

---

## Deploy

| Camada | Serviço |
| --- | --- |
| Site (frontend estático) | Vercel |
| Dados do site | `localStorage` (navegador) |
| API Flask (opcional) | Execução local ou servidor próprio, com Redis/Upstash |

O `vercel.json` configura a Vercel para publicar apenas a pasta `public/`, e o `.vercelignore` exclui a pasta `backend/` do deploy. Não há variáveis de ambiente nem banco para configurar: a cada `git push` na branch `main`, a Vercel publica a nova versão do site.

Para publicar do zero: suba o projeto para um repositório no GitHub e, na Vercel, clique em **Add New → Project**, importe o repositório e clique em **Deploy**.

---

## Convenção de Commits

Este projeto segue o padrão Conventional Commits:

```
feat:     nova funcionalidade
fix:      correção de bug
refactor: alteração de código sem mudança de comportamento
style:    ajustes visuais/formatação
docs:     documentação
chore:    tarefas de manutenção/configuração
```

Exemplo:

```
feat: adiciona filtro por tipo de produto
fix: resolve problema de subir com dados pré-cadastrados
docs: atualiza README com a estrutura do projeto
```

---

## Autor

**Gustavo Domingues**

- GitHub: https://github.com/GustavoDEVVV
- Instagram: https://www.instagram.com/gusta_dev0
- LinkedIn: https://www.linkedin.com/in/gustavo-domingues-da-silva-47bbb221b
- Portfólio: https://portifolio-ux-murex.vercel.app/
