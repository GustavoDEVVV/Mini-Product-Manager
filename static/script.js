(() => {
  "use strict";

  const API = "/api/produtos";
  const ESTOQUE_BAIXO = 5;

  const brl = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
  const inteiro = new Intl.NumberFormat("pt-BR");
  const decimal = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 3 });

  const estado = { produtos: [], filtro: "todos", editando: null };

  const $ = (seletor, raiz = document) => raiz.querySelector(seletor);
  const $$ = (seletor, raiz = document) => [...raiz.querySelectorAll(seletor)];

  function criar(tag, classe, texto) {
    const el = document.createElement(tag);
    if (classe) el.className = classe;
    if (texto !== undefined) el.textContent = texto;
    return el;
  }

  const reduzirMovimento = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------- comunicação com a API ---------------- */
  async function requisitar(url, opcoes = {}) {
    let resposta;
    try {
      resposta = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...opcoes,
      });
    } catch {
      throw new Error("Sem conexão com o servidor. Confira se o app.py está rodando.");
    }

    let dados = null;
    try {
      dados = await resposta.json();
    } catch {
      /* resposta sem corpo JSON */
    }

    if (!resposta.ok) {
      throw new Error((dados && dados.erro) || "Não foi possível concluir a ação.");
    }
    return dados;
  }

  /* ---------------- feedback ---------------- */
  let temporizadorToast;
  function mostrarToast(mensagem, tipo = "ok") {
    const toast = $("#toast");
    $("span", toast).textContent = mensagem;
    toast.classList.toggle("erro", tipo === "erro");
    toast.classList.add("visivel");
    clearTimeout(temporizadorToast);
    temporizadorToast = setTimeout(() => toast.classList.remove("visivel"), 3600);
  }

  function definirStatus(online) {
    const status = $("#status");
    status.classList.toggle("on", online);
    status.classList.toggle("off", !online);
    $("span", status).textContent = online ? "API online" : "API offline";
  }

  /* ---------------- renderização ---------------- */
  function renderResumo() {
    const ps = estado.produtos;
    const itens = ps.reduce((soma, p) => soma + p.estoque, 0);
    const valorTotal = ps.reduce((soma, p) => soma + p.preco * p.estoque, 0);
    const baixos = ps.filter((p) => p.estoque <= ESTOQUE_BAIXO).length;
    const fisicos = ps.filter((p) => p.tipo === "fisico").length;
    const media = ps.length ? ps.reduce((soma, p) => soma + p.preco, 0) / ps.length : 0;
    const maior = ps.reduce((m, p) => (!m || p.preco > m.preco ? p : m), null);

    $("#valor-total").textContent = brl.format(valorTotal);
    $("#qtd-produtos").textContent = inteiro.format(ps.length);
    $("#qtd-itens").textContent = inteiro.format(itens);
    $("#maior-preco").textContent = brl.format(maior ? maior.preco : 0);
    $("#maior-nome").textContent = maior ? maior.nome : "—";
    $("#preco-medio").textContent = brl.format(media);
    $("#chip-baixo").textContent = inteiro.format(baixos);

    $("#s-produtos").textContent = inteiro.format(ps.length);
    $("#s-itens").textContent = inteiro.format(itens);
    $("#s-fisicos").textContent = inteiro.format(fisicos);
    $("#s-baixo").textContent = inteiro.format(baixos);

    renderBarras();
  }

  function renderBarras() {
    const barras = $("#barras");
    barras.replaceChildren();
    const ultimos = estado.produtos.slice(-8);

    if (!ultimos.length) {
      [30, 55, 40, 70, 50, 85].forEach((h) => {
        const b = criar("span", "vazia");
        b.style.height = `${h}%`;
        barras.append(b);
      });
      return;
    }

    const maximo = Math.max(...ultimos.map((p) => p.preco));
    ultimos.forEach((p) => {
      const b = criar("span");
      b.style.height = `${Math.max(12, (p.preco / maximo) * 100)}%`;
      barras.append(b);
    });
  }

  function criarCartao(produto, indice) {
    const cartao = criar("article", `produto v${indice % 4}`);
    cartao.dataset.id = produto.id;

    cartao.append(criar("span", "fantasma", produto.nome.charAt(0).toUpperCase()));
    $(".fantasma", cartao).setAttribute("aria-hidden", "true");

    const topo = criar("div");
    const etiquetas = criar("div", "etiquetas");
    etiquetas.append(criar("span", "etiqueta", produto.tipo === "fisico" ? "Físico" : "Comum"));
    if (produto.estoque === 0) {
      etiquetas.append(criar("span", "etiqueta alerta", "Sem estoque"));
    } else if (produto.estoque <= ESTOQUE_BAIXO) {
      etiquetas.append(criar("span", "etiqueta alerta", "Estoque baixo"));
    }
    topo.append(etiquetas, criar("h3", "produto-nome", produto.nome));

    topo.append(
      criar("p", "produto-meta", `Estoque: ${inteiro.format(produto.estoque)} un.`)
    );
    if (produto.tipo === "fisico") {
      topo.append(criar("p", "produto-meta", `Peso: ${decimal.format(produto.peso)} kg`));
    }

    const rodape = criar("div", "produto-rodape");
    const preco = criar("p", "produto-preco", brl.format(produto.preco));
    preco.prepend(criar("small", "", "Preço"));

    const botao = criar("button", "btn btn-escuro", "Atualizar");
    botao.type = "button";
    botao.setAttribute("aria-label", `Atualizar ${produto.nome}`);
    botao.addEventListener("click", () => abrirEdicao(produto.id));

    rodape.append(preco, botao);
    cartao.append(topo, rodape);
    return cartao;
  }

  function renderLista() {
    const grade = $("#grade");
    grade.replaceChildren();

    const visiveis = estado.produtos.filter(
      (p) => estado.filtro === "todos" || p.tipo === estado.filtro
    );

    if (!visiveis.length) {
      const vazio = criar("div", "vazio");
      if (!estado.produtos.length) {
        vazio.append(
          criar("strong", "", "Nenhum produto cadastrado ainda."),
          criar("p", "", "Cadastre o primeiro produto para ver preço, estoque e resumo do catálogo aqui.")
        );
        const link = criar("a", "btn btn-lima", "Cadastrar produto");
        link.href = "#cadastrar";
        vazio.append(link);
      } else {
        vazio.append(
          criar("strong", "", "Nenhum produto neste filtro."),
          criar("p", "", "Escolha outro filtro para ver os demais produtos.")
        );
      }
      grade.append(vazio);
      return;
    }

    visiveis.forEach((p) => grade.append(criarCartao(p, estado.produtos.indexOf(p))));
  }

  function renderizar() {
    renderResumo();
    renderLista();
  }

  function destacarCartao(id) {
    const cartao = $(`.produto[data-id="${id}"]`);
    if (!cartao) return;
    cartao.classList.add("novo");
    cartao.scrollIntoView({ behavior: reduzirMovimento() ? "auto" : "smooth", block: "center" });
    setTimeout(() => cartao.classList.remove("novo"), 1800);
  }

  /* ---------------- carregar (GET) ---------------- */
  async function carregar() {
    try {
      estado.produtos = await requisitar(API);
      definirStatus(true);
    } catch (e) {
      definirStatus(false);
      mostrarToast(e.message, "erro");
    }
    renderizar();
  }

  /* ---------------- filtros ---------------- */
  $$(".filtro").forEach((botao) => {
    botao.addEventListener("click", () => {
      estado.filtro = botao.dataset.filtro;
      $$(".filtro").forEach((b) => {
        const ativo = b === botao;
        b.classList.toggle("ativo", ativo);
        b.setAttribute("aria-pressed", String(ativo));
      });
      renderLista();
    });
  });

  /* ---------------- cadastrar (POST) ---------------- */
  const formCadastro = $("#form-cadastro");
  const campoPeso = $("#campo-peso");
  const inputPeso = $("#f-peso");
  const erroCadastro = $("#form-erro");

  const tipoSelecionado = () => formCadastro.elements.tipo.value;

  function atualizarTipo() {
    const fisico = tipoSelecionado() === "fisico";
    campoPeso.hidden = !fisico;
    inputPeso.required = fisico;
  }

  function atualizarPrevia() {
    const preco = parseFloat($("#f-preco").value);
    const estoque = parseInt($("#f-estoque").value, 10);
    const total = Number.isFinite(preco) && Number.isFinite(estoque) ? preco * estoque : 0;
    $("#total-previa").textContent = brl.format(total);
  }

  function limparErros(form, areaErro) {
    areaErro.textContent = "";
    $$("input", form).forEach((i) => i.removeAttribute("aria-invalid"));
  }

  function validarCampos(inputs, areaErro) {
    for (const input of inputs) {
      if (input.closest("[hidden]")) continue;
      if (!input.checkValidity()) {
        input.setAttribute("aria-invalid", "true");
        areaErro.textContent = mensagemDe(input);
        input.focus();
        return false;
      }
    }
    return true;
  }

  function mensagemDe(input) {
    const rotulo = ($(`label[for="${input.id}"]`) || {}).textContent || "Campo";
    if (input.validity.valueMissing) return `Preencha o campo “${rotulo}”.`;
    if (input.validity.rangeUnderflow) {
      return input.min === "0"
        ? `O campo “${rotulo}” não pode ser negativo.`
        : `O campo “${rotulo}” deve ser maior que zero.`;
    }
    return `Confira o valor do campo “${rotulo}”.`;
  }

  formCadastro.addEventListener("change", (e) => {
    if (e.target.name === "tipo") atualizarTipo();
  });
  formCadastro.addEventListener("input", atualizarPrevia);
  formCadastro.addEventListener("reset", () => {
    // o reset do navegador acontece depois deste evento
    setTimeout(() => {
      atualizarTipo();
      atualizarPrevia();
      limparErros(formCadastro, erroCadastro);
    });
  });

  formCadastro.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    limparErros(formCadastro, erroCadastro);

    const inputs = $$("input[type=text], input[type=number]", formCadastro);
    if (!validarCampos(inputs, erroCadastro)) return;

    const corpo = {
      tipo: tipoSelecionado(),
      nome: $("#f-nome").value,
      preco: $("#f-preco").value,
      estoque: $("#f-estoque").value,
    };
    if (corpo.tipo === "fisico") corpo.peso = inputPeso.value;

    const botao = $("#btn-cadastrar");
    botao.disabled = true;
    try {
      const criado = await requisitar(API, { method: "POST", body: JSON.stringify(corpo) });
      estado.produtos.push(criado);
      definirStatus(true);

      // mostra o novo produto mesmo que o filtro atual o esconda
      if (estado.filtro !== "todos" && estado.filtro !== criado.tipo) {
        $('.filtro[data-filtro="todos"]').click();
      }

      formCadastro.reset();
      renderizar();
      mostrarToast("Produto cadastrado com sucesso!");
      destacarCartao(criado.id);
    } catch (e) {
      erroCadastro.textContent = e.message;
      mostrarToast(e.message, "erro");
    } finally {
      botao.disabled = false;
    }
  });

  /* ---------------- atualizar (PATCH) ---------------- */
  const modal = $("#modal-edicao");
  const formEdicao = $("#form-edicao");
  const erroEdicao = $("#edicao-erro");

  function abrirEdicao(id) {
    const produto = estado.produtos.find((p) => p.id === id);
    if (!produto) return;

    estado.editando = id;
    limparErros(formEdicao, erroEdicao);
    $("#modal-nome").textContent = produto.nome;
    $("#e-preco").value = produto.preco.toFixed(2);
    $("#e-estoque").value = produto.estoque;
    modal.showModal();
    $("#e-preco").focus();
    $("#e-preco").select();
  }

  $("#btn-cancelar").addEventListener("click", () => modal.close());
  modal.addEventListener("close", () => {
    estado.editando = null;
  });
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.close(); // clique no fundo escuro
  });

  formEdicao.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    limparErros(formEdicao, erroEdicao);

    const inputs = $$("input", formEdicao);
    if (!validarCampos(inputs, erroEdicao)) return;

    const id = estado.editando;
    const botao = $("#btn-salvar");
    botao.disabled = true;
    try {
      const atualizado = await requisitar(`${API}/${id}`, {
        method: "PATCH",
        body: JSON.stringify({
          preco: $("#e-preco").value,
          estoque: $("#e-estoque").value,
        }),
      });

      const posicao = estado.produtos.findIndex((p) => p.id === id);
      if (posicao >= 0) estado.produtos[posicao] = atualizado;

      modal.close();
      renderizar();
      mostrarToast("Produto atualizado com sucesso!");
      destacarCartao(id);
    } catch (e) {
      erroEdicao.textContent = e.message;
    } finally {
      botao.disabled = false;
    }
  });

  /* ---------------- início ---------------- */
  atualizarTipo();
  atualizarPrevia();
  carregar();
})();
