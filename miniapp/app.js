(() => {
  const tg = window.Telegram?.WebApp;
  tg?.ready();
  tg?.expand();
  const toast = document.getElementById("toast");
  let toastTimer;
  function notify(message) {
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2800);
    tg?.HapticFeedback?.notificationOccurred("success");
  }
  document.getElementById("addGroup").addEventListener("click", () => {
    notify("Открой @nexamoderbot в Telegram и добавь бота в нужную группу.");
    tg?.openTelegramLink?.("https://t.me/nexamoderbot");
  });
  document.getElementById("learnMore").addEventListener("click", () => {
    document.querySelector(".plans").scrollIntoView({behavior:"smooth",block:"center"});
  });
  document.querySelectorAll("[data-plan]").forEach(button => {
    button.addEventListener("click", () => notify("Тариф " + button.dataset.plan + ": оформление подписки ещё не подключено."));
  });
  const user = tg?.initDataUnsafe?.user;
  if (user?.first_name) {
    const heading = document.querySelector(".hero h1");
    heading.setAttribute("aria-label", "Добро пожаловать, " + user.first_name);
  }
})();