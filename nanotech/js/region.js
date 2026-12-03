(() => {
  const REGION_KEY = "nanotech-region";
  const LANG_KEY = "nanotech-lang";
  const REGIONS = ["us", "hk", "cn", "au", "sea"];
  const REGION_LANG_LOCK = { us: "en", au: "en", sea: "en", cn: "zh-Hans" };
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

  const pathRegion = currentFromPath();
  const stored = readRegion();
  const active = pathRegion || (REGIONS.includes(stored) ? stored : null);
  if (active) {
    setRegionAttr(active);
    if (pathRegion) writeRegion(pathRegion);
  }

  document.querySelectorAll("[data-region-link]").forEach((el) => {
    el.addEventListener("click", () => {
      const region = el.getAttribute("data-region-link");
      if (!REGIONS.includes(region)) return;
      writeRegion(region);
      try {
        if (REGION_LANG_LOCK[region]) {
          localStorage.setItem(LANG_KEY, REGION_LANG_LOCK[region]);
        } else if (region === "hk") {
          localStorage.setItem(LANG_KEY, "zh-Hant");
        }
      } catch {
        /* ignore */
      }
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
  const prefix = pathRegion ? ".." : ".";
  document.querySelectorAll("[data-region-home]").forEach((el) => {
    const r = root.getAttribute("data-region");
    if (r && REGIONS.includes(r)) {
      el.setAttribute("href", `${prefix === ".." ? "../" : ""}${r}/index.html`.replace(/^\.\//, ""));
      if (!pathRegion) el.setAttribute("href", `${r}/index.html`);
    }
  });
})();
