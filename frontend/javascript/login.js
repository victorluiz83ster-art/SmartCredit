document.addEventListener("DOMContentLoaded", () => {
  const tabLogin = document.getElementById("tabLogin");
  const tabRegistro = document.getElementById("tabRegistro");
  const formLogin = document.getElementById("formLogin");
  const formRegistro = document.getElementById("formRegistro");

  if (getUsuario()) {
    window.location.href = "index.html";
    return;
  }

  tabLogin?.addEventListener("click", () => {
    tabLogin.classList.add("active");
    tabRegistro?.classList.remove("active");
    formLogin.style.display = "block";
    formRegistro.style.display = "none";
    limparAlerta("alertaAuth");
  });

  tabRegistro?.addEventListener("click", () => {
    tabRegistro.classList.add("active");
    tabLogin?.classList.remove("active");
    formRegistro.style.display = "block";
    formLogin.style.display = "none";
    limparAlerta("alertaAuth");
  });

  formLogin?.addEventListener("submit", async (e) => {
    e.preventDefault();
    limparAlerta("alertaAuth");

    const email = document.getElementById("loginEmail").value.trim();
    const senha = document.getElementById("loginSenha").value;

    try {
      const resp = await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, senha }),
      });

      salvarSessao(resp.token || "sessao-ativa", resp.usuario);
      window.location.href = "index.html";
    } catch (erro) {
      exibirAlerta("alertaAuth", erro.message, "error");
    }
  });

  formRegistro?.addEventListener("submit", async (e) => {
    e.preventDefault();
    limparAlerta("alertaAuth");

    const nome = document.getElementById("regNome").value.trim();
    const email = document.getElementById("regEmail").value.trim();
    const senha = document.getElementById("regSenha").value;

    try {
      await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify({ nome, email, senha }),
      });

      exibirAlerta(
        "alertaAuth",
        "Conta criada com sucesso! Faça login para acessar o painel.",
        "success"
      );

      document.getElementById("loginEmail").value = email;
      document.getElementById("loginSenha").value = "";
      tabLogin?.click();
    } catch (erro) {
      exibirAlerta("alertaAuth", erro.message, "error");
    }
  });
});