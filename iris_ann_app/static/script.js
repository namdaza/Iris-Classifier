document.addEventListener("DOMContentLoaded", () => {
  // Button color cycler
  const cycleButtons = () => {
    const buttons = document.querySelectorAll("button");
    buttons.forEach(btn => {
      btn.addEventListener("click", () => {
        const variants = ["primary","alt1","alt2"];
        let idx = variants.findIndex(v => btn.classList.contains(`btn-${v}`));
        idx = (idx + 1) % variants.length;
        variants.forEach(v => btn.classList.remove(`btn-${v}`));
        btn.classList.add(`btn-${variants[idx]}`);
      });
    });
  };
  cycleButtons();

  // Sync number inputs with sliders + derived chips
  const names = ["sepal_length","sepal_width","petal_length","petal_width"];
  const get = id => document.getElementById(id);
  const updateChips = () => {
    const sl = parseFloat(get("sepal_length").value || "0");
    const sw = parseFloat(get("sepal_width").value || "0");
    const pl = parseFloat(get("petal_length").value || "0");
    const pw = parseFloat(get("petal_width").value || "0");
    const pr = pw ? (pl/pw) : 0;
    const sr = sw ? (sl/sw) : 0;
    const pa = pl*pw;
    const fix = n => (isFinite(n) ? n.toFixed(2) : "–");
    const petal_ratio = document.getElementById("petal_ratio");
    const sepal_ratio = document.getElementById("sepal_ratio");
    const petal_area = document.getElementById("petal_area");
    if (petal_ratio) petal_ratio.textContent = fix(pr);
    if (sepal_ratio) sepal_ratio.textContent = fix(sr);
    if (petal_area) petal_area.textContent = fix(pa);
  };

  names.forEach(n => {
    const num = get(n);
    const slid = get("s_" + n);
    if (num && slid) {
      const sync = () => { if (document.activeElement !== num) num.value = slid.value; updateChips(); };
      slid.addEventListener("input", sync);
      num.addEventListener("input", () => { slid.value = num.value; updateChips(); });
      // initial sync on load if value present
      if (num.value) slid.value = num.value;
    }
  });
  updateChips();

  // Lucky randomizer within ranges (read from data attributes via script tag or from page text? We encode here directly)
  const ranges = {
    sepal_length: [4.3, 7.9],
    sepal_width: [2.0, 4.4],
    petal_length: [1.0, 6.9],
    petal_width: [0.1, 2.5]
  };
  const rnd = (a,b) => (Math.random()*(b-a)+a).toFixed(1);
  const lucky = document.getElementById("lucky");
  if (lucky) {
    lucky.addEventListener("click", () => {
      names.forEach(k => {
        const val = rnd(ranges[k][0], ranges[k][1]);
        get(k).value = val;
        get("s_"+k).value = val;
      });
      updateChips();
    });
  }
  const clearBtn = document.getElementById("clear");
  if (clearBtn) clearBtn.addEventListener("click", () => {
    names.forEach(k => { get(k).value = ""; });
    updateChips();
  });

  // Modal infrastructure (light theme while open)
  const overlay = document.createElement("div");
  overlay.className = "modal-overlay";
  document.body.appendChild(overlay);

  const modal = document.createElement("div");
  modal.className = "modal";
  modal.innerHTML = `
    <div class="modal-card">
      <div class="modal-header">
        <div class="modal-title">Prediction</div>
        <button class="modal-close" aria-label="Close">×</button>
      </div>
      <div class="modal-body">
        <div class="badge" id="pred-label"></div>
        <p id="pred-message" style="margin:.5rem 0 0.25rem 0;"></p>
        <p id="pred-confidence" style="opacity:.85"></p>
        <p id="pred-fact" style="margin-top:.25rem"></p>
        <details style="margin-top:6px">
          <summary>Raw probabilities</summary>
          <pre id="pred-probs"></pre>
        </details>
      </div>
      <div class="modal-footer">
        <button class="btn btn-primary modal-close">Close</button>
      </div>
    </div>`;
  document.body.appendChild(modal);

  const openModal = () => {
    document.body.classList.add("theme-light");
    overlay.style.display = "block";
    modal.style.display = "block";
  };
  const closeModal = () => {
    modal.style.display = "none";
    overlay.style.display = "none";
    document.body.classList.remove("theme-light");
  };
  modal.querySelectorAll(".modal-close").forEach(el => el.addEventListener("click", closeModal));
  overlay.addEventListener("click", closeModal);

  // If backend passed a prediction, fill and show
  const predScript = document.getElementById("prediction-json");
  if (predScript) {
    try {
      const pred = JSON.parse(predScript.textContent);
      const labelEl = document.getElementById("pred-label");
      const msgEl = document.getElementById("pred-message");
      const confEl = document.getElementById("pred-confidence");
      const factEl = document.getElementById("pred-fact");
      const probsEl = document.getElementById("pred-probs");
      labelEl.textContent = pred.label;
      msgEl.innerHTML = pred.message;
      confEl.textContent = `Confidence: ${(pred.confidence * 100).toFixed(2)}%  •  Model: ${pred.model_used}`;
      if (pred.fact) factEl.textContent = "Fun fact: " + pred.fact;
      probsEl.textContent = JSON.stringify(pred.probs, null, 2);
      openModal();
    } catch (e) {
      console.error("Failed to parse prediction JSON", e);
    }
  }

  // Keep illustration image preview on client selection
  const flowerInput = document.getElementById("flower_image");
  if (flowerInput) {
    flowerInput.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const url = URL.createObjectURL(file);
      let preview = document.querySelector(".preview");
      if (!preview) {
        preview = document.createElement("div");
        preview.className = "preview";
        flowerInput.parentElement.appendChild(preview);
      }
      preview.innerHTML = `<img src="${url}" alt="Uploaded flower">`;
    });
  }
});
