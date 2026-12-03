(() => {
  const REGION_KEY = "nanotech-region";
  const REGIONS = ["us", "hk", "cn", "au", "sea"];
  const root = document.documentElement;

  function readRegion() {
    try {
      return localStorage.getItem(REGION_KEY);
    } catch {
      return null;
    }
  }

  function writeRegion(region) {
    try {
      localStorage.setItem(REGION_KEY, region);
    } catch {
      /* ignore */
    }
  }

  function currentFromPath() {
    const m = location.pathname.match(/\/(us|hk|cn|au|sea)(?:\/|$)/);
    return m ? m[1] : null;
  }

  function setRegionAttr(region) {
    if (REGIONS.includes(region)) root.setAttribute("data-region", region);
  }

  /* Only stamp data-region on real desk paths so shared/gateway pages
     keep full 繁／简／EN UI (locale CSS locks key off data-region). */
  const pathRegion = currentFromPath();
  const stored = readRegion();
  if (pathRegion) {
    setRegionAttr(pathRegion);
    writeRegion(pathRegion);
  }

  const preferred = pathRegion || (REGIONS.includes(stored) ? stored : null);

  document.querySelectorAll("[data-region-link]").forEach((el) => {
    el.addEventListener("click", () => {
      const region = el.getAttribute("data-region-link");
      if (REGIONS.includes(region)) writeRegion(region);
    });
  });

  /* Gateway: resume last region */
  const resume = document.querySelector("[data-region-resume]");
  if (resume) {
    const r = readRegion();
    if (r && REGIONS.includes(r)) {
      resume.hidden = false;
      const a = resume.querySelector("a");
      if (a) a.href = `${r}/index.html`;
    }
  }

  /* Shared root pages: rewrite regional nav targets when possible */
  document.querySelectorAll("[data-region-home]").forEach((el) => {
    if (!preferred || !REGIONS.includes(preferred)) return;
    if (!pathRegion) el.setAttribute("href", `${preferred}/index.html`);
  });
})();
