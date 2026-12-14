(() => {
  const byId = id => document.getElementById(id);
  const form = byId("holder-form");
  const button = byId("build-holder");
  const reset = form?.querySelector("[type=reset]");
  const slider = byId("coverage-slider");
  const coverage = byId("coverage");
  const error = byId("holder-error");
  const status = byId("build-status");
  const partLink = byId("view-part");
  const mm = number => Number(number.toFixed(3));
  const dimensions = values => values.map(mm).join(" × ") + " mm";
  let revision = 0;
  let timer;

  function draw(plan) {
    const svg = byId("drawing");
    svg.replaceChildren();
    function shape(tag, attrs, text) {
      const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, value] of Object.entries(attrs)) el.setAttribute(name, value);
      if (text) el.textContent = text;
      svg.append(el);
    }
    const [w, h, d] = plan.outside_mm;
    const [cols, rows] = plan.grid;
    const visible = plan.height - plan.engaged_mm;
    const scale = Math.min(262 / (h + visible), 410 / (w + d));
    const middle = 300 + (w - d) * scale / 4;
    const centres = [middle - 55 - w * scale / 2, middle + 55 + d * scale / 2];
    const bottom = 168 + scale * (h + visible) / 2;
    const rim = bottom - h * scale;
    const seat = rim + plan.engaged_mm * scale;
    const top = rim - visible * scale;
    const line = (x1,y1,x2,y2,cls) => shape("line", {x1,y1,x2,y2,class:cls});
    const rect = (x,y,width,height,cls,rx=0) => shape("rect",{x,y,width,height,rx,class:cls});
    const label = (x,y,text,cls) => shape("text",{x,y,class:cls},text);
    [w,d].forEach((size, view) => {
      const cx = centres[view];
      const left = cx - size * scale / 2;
      const right = cx + size * scale / 2;
      const tool = (view ? plan.depth : plan.width) * scale;
      const opening = tool + 2 * scale;
      rect(left,rim,size*scale,h*scale,"body",view ? 0 : 5*scale);
      rect(cx-opening/2,rim,opening,seat-rim,"void");
      rect(cx-tool/2,top,tool,seat-top,"tool");
      line(cx-opening/2,seat,cx+opening/2,seat,"seat");
      if (!view) {
        for (let col=0; col<=2*(cols-1); col++) {
          for (let row=0; row<=2*(rows-1); row++) {
            if (row && col && col !== 2*(cols-1)) continue;
            shape("circle",{cx:left+(7+col*7.5)*scale,cy:bottom-(7+row*7.5)*scale,
              r:(row%2 || col%2 ? 1.8 : 3.25)*scale,class:"hole"});
          }
        }
      } else {
        line(cx,seat+1,cx,bottom,"seam");
      }
      const y = bottom+15;
      line(left,y,right,y,"leader");
      for (const x of [left,right]) line(x,y-5,x,y+5,"leader");
      label(cx,y+20,size+" mm","dimension");
      label(cx,top-16,view ? "Side" : "Front","caption");
    });
    const x = centres[0]-w*scale/2-16;
    line(x,rim,x,bottom,"leader");
    for (const y of [rim,bottom]) line(x-5,y,x+5,y,"leader");
    shape("text",{transform:"translate("+(x-10)+" "+((rim+bottom)/2)+") rotate(-90)",class:"dimension"},h+" mm");
    const xSeat = centres[1]+d*scale/2+16;
    line(xSeat,rim,xSeat,seat,"leader");
    for (const y of [rim,seat]) line(xSeat-5,y,xSeat+5,y,"leader");
    shape("text",{transform:"translate("+(xSeat+20)+" "+((rim+seat)/2)+") rotate(-90)",class:"dimension"},mm(plan.engaged_mm)+" mm");
  }

  function showError(message) {
    error.hidden = !message;
    byId("error-message").textContent = message;
  }

  async function request(url, data) {
    const response = await fetch(url, data ? {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)
    } : {cache:"no-store"});
    if (!response.headers.get("content-type")?.includes("application/json"))
      throw new Error("The server could not complete this request. Check the server log.");
    const value = await response.json();
    if (!response.ok) throw Object.assign(new Error(value.error), {design:value.design});
    return value;
  }

  function renderPreview(result, blank) {
    byId("tool-id").textContent = blank || !result ? "—" : result.tool_oomp_id;
    byId("holder-id").textContent = blank || !result ? "—" : result.oomp_id;
    byId("diagram").hidden = byId("sizes").hidden = !result;
    if (!result) {
      byId("engagement").textContent = "";
      return;
    }
    byId("grid").textContent = result.grid.join(" × ") + " units";
    byId("outside").textContent = dimensions(result.outside_mm);
    byId("opening").textContent = dimensions(result.opening_mm);
    byId("halves").textContent = mm(result.outside_mm[2]/2) + " mm each";
    byId("plates").textContent = result.plate_count === 2 ? "2 plates · one half each" :
      result.plate_count === 1 ? "1 plate · both halves" : "Doesn’t fit";
    byId("engagement").textContent = mm(result.engaged_mm) + " mm inside · " +
      mm(result.height-result.engaged_mm) + " mm above the rim";
    draw(result);
  }

  async function watchBuild(panel) {
    renderPreview(JSON.parse(byId("saved-design").textContent),false);
    try {
      while (true) {
        const job = await request(panel.dataset.status);
        if (job.state === "done") {
          window.location.reload();
          return;
        }
        if (job.state === "failed") {
          status.textContent = "Build failed";
          byId("build-description").textContent = "Your configuration is saved. Review the error and retry the build.";
          byId("retry-holder").hidden = false;
          showError(job.error);
          return;
        }
        await new Promise(resolve => setTimeout(resolve,1500));
      }
    } catch (err) {
      status.textContent = "Build status unavailable";
      byId("build-description").textContent = "Reload this page to check for the finished files.";
      showError(err.message);
    }
  }

  if (byId("holder-build")) {
    watchBuild(byId("holder-build"));
    return;
  }

  function schedule() {
    const current = ++revision;
    clearTimeout(timer);
    button.disabled = true;
    partLink.hidden = true;
    status.textContent = "";
    showError("");
    timer = setTimeout(async () => {
      const data = Object.fromEntries(new FormData(form));
      const blank = !data.taxonomy.trim();
      if (blank) data.taxonomy = "tool, example";
      try {
        const result = await request(form.dataset.preview,data);
        if (current !== revision) return;
        renderPreview(result,blank);
        button.disabled = blank || !form.checkValidity();
      } catch (err) {
        if (current !== revision) return;
        showError(err.message);
        renderPreview(err.design,blank);
      }
    },120);
  }
  form.addEventListener("input", event => {
    if (event.target === slider) coverage.value = slider.value;
    if (event.target === coverage) slider.value = coverage.value;
    schedule();
  });
  form.addEventListener("reset", schedule);
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (button.disabled) return;
    const data = Object.fromEntries(new FormData(form));
    byId("holder-inputs").disabled = button.disabled = reset.disabled = true;
    showError("");
    status.textContent = "Saving configuration…";
    try {
      const job = await request(form.action,data);
      status.textContent = "Configuration saved. Opening the holder…";
      partLink.href = job.part + "#files";
      partLink.hidden = false;
      window.location.assign(job.part);
    } catch (err) {
      status.textContent = "";
      button.disabled = false;
      showError(err.message);
      error.scrollIntoView({block:"nearest"});
    } finally {
      byId("holder-inputs").disabled = reset.disabled = false;
    }
  });
  schedule();
})();
