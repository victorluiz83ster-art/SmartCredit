const API_BASE = "http://127.0.0.1:5000/api";

function getToken() {
  return localStorage.getItem("smartcredit_token");
}

function getUsuario() {
  const raw = localStorage.getItem("smartcredit_usuario");
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch (_) {
    return null;
  }
}

function salvarSessao(token, usuario) {
  localStorage.setItem("smartcredit_token", token);
  localStorage.setItem("smartcredit_usuario", JSON.stringify(usuario));
}

function limparSessao() {
  localStorage.removeItem("smartcredit_token");
  localStorage.removeItem("smartcredit_usuario");
}

function protegerPagina() {
  const usuario = getUsuario();
  if (!usuario) {
    window.location.href = "login.html";
    return false;
  }

  const elUsuario = document.getElementById("usuarioLogado");
  if (elUsuario) {
    elUsuario.textContent = `${usuario.nome} (${usuario.email})`;
  }

  const btnSair = document.getElementById("btnSair");
  if (btnSair) {
    btnSair.addEventListener("click", () => {
      limparSessao();
      window.location.href = "login.html";
    });
  }

  return true;
}

async function apiFetch(endpoint, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const url = `${API_BASE}${endpoint}`;
  let response;

  try {
    response = await fetch(url, { ...options, headers });
  } catch (_) {
    throw new Error(
      "Não foi possível conectar à API Flask em http://127.0.0.1:5000. Verifique se o back-end está em execução."
    );
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json();
  } else {
    const texto = await response.text();
    data = texto ? { erro: texto } : null;
  }

  if (!response.ok) {
    throw new Error(data?.erro || data?.mensagem || `Erro HTTP ${response.status}`);
  }

  return data;
}

function formatarMoeda(valor) {
  const numero = Number(valor || 0);
  return numero.toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

function formatarPercentual(valor) {
  const numero = Number(valor || 0);
  const pct = numero <= 1 ? numero * 100 : numero;
  return `${pct.toFixed(1)}%`;
}

function formatarDataHora(isoOuTexto) {
  if (!isoOuTexto) return "-";
  const data = new Date(String(isoOuTexto).replace(" ", "T"));
  if (Number.isNaN(data.getTime())) return String(isoOuTexto);
  return data.toLocaleString("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function exibirAlerta(elementId, mensagem, tipo = "info") {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = mensagem;
  el.className = `alert alert-${tipo} show`;
  el.style.display = "block";
}

function limparAlerta(elementId) {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = "";
  el.className = "alert";
  el.style.display = "none";
}