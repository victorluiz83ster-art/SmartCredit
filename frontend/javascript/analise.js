let solicitantesCache = [];

document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerPagina()) return;

  await carregarSolicitantesSelect();

  const selectEl = document.getElementById("solicitanteSelect");
  selectEl?.addEventListener("change", atualizarResumoPerfil);

  document
    .getElementById("formAnalise")
    ?.addEventListener("submit", executarAnalise);
});

async function carregarSolicitantesSelect() {
  const selectEl = document.getElementById("solicitanteSelect");
  if (!selectEl) return;

  try {
    solicitantesCache = await apiFetch("/solicitantes");
    if (!solicitantesCache.length) {
      selectEl.innerHTML = `<option value="">Nenhum solicitante cadastrado</option>`;
      return;
    }

    selectEl.innerHTML =
      `<option value="">Selecione um solicitante...</option>` +
      solicitantesCache
        .map(
          (s) =>
            `<option value="${s.id}">#${s.id} — ${s.nome} (${s.cpf})</option>`
        )
        .join("");

    const params = new URLSearchParams(window.location.search);
    const idParam = params.get("solicitante_id");
    if (idParam) {
      selectEl.value = idParam;
      atualizarResumoPerfil();
    }
  } catch (erro) {
    selectEl.innerHTML = `<option value="">Erro ao carregar solicitantes</option>`;
    exibirAlerta("alertaAnalise", erro.message, "error");
  }
}

function atualizarResumoPerfil() {
  const selectEl = document.getElementById("solicitanteSelect");
  const resumoBox = document.getElementById("resumoPerfil");
  if (!selectEl || !resumoBox) return;

  const selecionado = solicitantesCache.find(
    (s) => String(s.id) === String(selectEl.value)
  );

  if (!selecionado) {
    resumoBox.style.display = "none";
    return;
  }

  document.getElementById("perfilRenda").textContent = formatarMoeda(
    selecionado.renda_mensal
  );
  document.getElementById("perfilDivida").textContent = formatarMoeda(
    selecionado.divida_atual
  );
  document.getElementById("perfilEmprego").textContent = `${
    selecionado.tempo_emprego_meses || 0
  } meses`;
  document.getElementById("perfilInadimplencia").textContent =
    Number(selecionado.historico_inadimplencia) === 1 ? "Sim (1)" : "Não (0)";

  resumoBox.style.display = "block";
}

async function executarAnalise(e) {
  e.preventDefault();
  limparAlerta("alertaAnalise");

  const solicitanteId = Number(
    document.getElementById("solicitanteSelect").value
  );
  const valorSolicitado = Number(
    document.getElementById("valorSolicitado").value
  );
  const prazoMeses = Number(document.getElementById("prazoMeses").value);

  if (!solicitanteId || valorSolicitado <= 0 || prazoMeses <= 0) {
    exibirAlerta(
      "alertaAnalise",
      "Selecione um solicitante e informe valor e prazo válidos.",
      "error"
    );
    return;
  }

  try {
    const res = await apiFetch("/analise/avaliar", {
      method: "POST",
      body: JSON.stringify({
        solicitante_id: solicitanteId,
        valor_solicitado: valorSolicitado,
        prazo_meses: prazoMeses,
      }),
    });

    renderizarResultadoAnalise(res, solicitanteId, valorSolicitado, prazoMeses);
    exibirAlerta(
      "alertaAnalise",
      "Estimativa registrada no banco SQLite e disponível no histórico (sujeita à revisão humana).",
      "success"
    );
  } catch (erro) {
    exibirAlerta("alertaAnalise", erro.message, "error");
  }
}

function renderizarResultadoAnalise(res, solicitanteId, valorSolicitado, prazoMeses) {
  document.getElementById("placeholderResultado").style.display = "none";
  document.getElementById("painelResultado").style.display = "block";

  const score = Number(res.score_estimado ?? res.score ?? 0);
  const prob = Number(res.probabilidade_risco ?? 0);
  const classificacao = res.classificacao_risco || "Em revisão";

  document.getElementById("resScore").textContent = String(score);
  document.getElementById("resClassificacao").textContent = classificacao;
  document.getElementById("resProbabilidade").textContent =
    formatarPercentual(prob);

  const badge = document.getElementById("resBadge");
  badge.textContent = classificacao;
  const lower = classificacao.toLowerCase();
  if (lower.includes("baixo")) {
    badge.className = "badge badge-success";
  } else if (lower.includes("moderado")) {
    badge.className = "badge badge-warning";
  } else {
    badge.className = "badge badge-danger";
  }

  const pctBarra = Math.max(0, Math.min(100, (score / 1000) * 100));
  document.getElementById("barraScore").style.width = `${pctBarra}%`;

  const solicitante = solicitantesCache.find(
    (s) => Number(s.id) === Number(solicitanteId)
  );
  const renda = Math.max(Number(solicitante?.renda_mensal || 1), 1);
  const divida = Number(solicitante?.divida_atual || 0);
  const parcela = valorSolicitado / Math.max(prazoMeses, 1);
  const comprometimento = (divida + parcela) / renda;

  document.getElementById("resComprometimento").textContent =
    formatarPercentual(comprometimento);
  document.getElementById("resOrigem").textContent = "API Flask (SQLite)";
  document.getElementById("resJustificativa").textContent =
    res.justificativa_tecnica || "Estimativa calculada para apoio à análise.";
  document.getElementById("resParecerHumano").textContent =
    res.parecer_revisao_humana ||
    "Requer revisão humana antes de qualquer encaminhamento.";
  document.getElementById("resAvisoGovernanca").textContent =
    res.aviso_governanca ||
    "Finalidade acadêmica e demonstrativa: estimativa de apoio à análise, não substitui revisão humana, atenção a vieses e LGPD.";
}