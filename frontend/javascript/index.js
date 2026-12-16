document.addEventListener("DOMContentLoaded", async () => {
  if (!protegerPagina()) return;

  await verificarHealth();
  await carregarHistoricoDashboard();
});

async function verificarHealth() {
  const statusEl = document.getElementById("statusApi");
  if (!statusEl) return;

  try {
    const health = await apiFetch("/health");
    const banco = health?.banco || "sqlite3";
    statusEl.textContent = `API Flask online (127.0.0.1:5000) • Banco: ${banco} • Apoio à análise com revisão humana`;
  } catch (erro) {
    statusEl.textContent = `Falha na conexão com a API: ${erro.message}`;
    exibirAlerta("alertaDashboard", erro.message, "error");
  }
}

function badgeClassificacao(classificacao) {
  const texto = String(classificacao || "").toLowerCase();
  if (texto.includes("baixo")) return "badge badge-success";
  if (texto.includes("moderado")) return "badge badge-warning";
  return "badge badge-danger";
}

async function carregarHistoricoDashboard() {
  const tbody = document.getElementById("tabelaHistorico");
  try {
    const historico = await apiFetch("/analise/historico");
    const lista = Array.isArray(historico) ? historico : [];

    const total = lista.length;
    const baixoRisco = lista.filter((item) =>
      String(item.classificacao_risco || "").toLowerCase().includes("baixo")
    ).length;
    const taxaBaixoRisco = total > 0 ? ((baixoRisco / total) * 100).toFixed(1) : "0.0";
    const somaScore = lista.reduce(
      (acc, item) => acc + Number(item.score_estimado ?? item.score ?? 0),
      0
    );
    const scoreMedio = total > 0 ? Math.round(somaScore / total) : 0;

    document.getElementById("kpiTotal").textContent = String(total);
    document.getElementById("kpiAprovadas").textContent = String(baixoRisco);
    document.getElementById("kpiTaxa").textContent = `${taxaBaixoRisco}%`;
    document.getElementById("kpiScore").textContent = String(scoreMedio);

    if (!tbody) return;

    if (!lista.length) {
      tbody.innerHTML = `
        <tr>
          <td colspan="9">Nenhuma análise registrada até o momento. Acesse "Análise de Crédito" para simular.</td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = lista
      .map((item) => {
        const nomeSolicitante =
          item.solicitante_nome || `Solicitante #${item.solicitante_id}`;
        const score = item.score_estimado ?? item.score ?? "-";
        const classificacao = item.classificacao_risco || "Em revisão";
        const revisao =
          item.parecer_revisao_humana || "Requer revisão humana de apoio.";

        return `
          <tr>
            <td>${item.id}</td>
            <td><strong>${nomeSolicitante}</strong></td>
            <td>${formatarMoeda(item.valor_solicitado)}</td>
            <td>${item.prazo_meses} meses</td>
            <td>${formatarPercentual(item.probabilidade_risco)}</td>
            <td><strong>${score}</strong></td>
            <td><span class="${badgeClassificacao(classificacao)}">${classificacao}</span></td>
            <td>${revisao}</td>
            <td>${formatarDataHora(item.criado_em)}</td>
          </tr>
        `;
      })
      .join("");
  } catch (erro) {
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="9">Erro ao carregar histórico: ${erro.message}</td></tr>`;
    }
    exibirAlerta("alertaDashboard", erro.message, "error");
  }
}