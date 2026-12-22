// The filters on the front page. Without this script every bug is on show.
(() => {
  const bar = document.querySelector(".filters");
  const cards = [...document.querySelectorAll(".card")];
  const on = { status: null, kind: null };
  const show = () => {
    let n = 0;
    for (const c of cards) {
      // A false alarm has no kind of bug to filter by.
      const innocent = c.dataset.status === "innocent";
      const fits = (!on.status || c.dataset.status === on.status)
        && (!on.kind || (!innocent && c.dataset.kind === on.kind));
      c.hidden = !fits;
      n += fits;
    }
    for (const r of document.querySelectorAll(".room")) {
      r.hidden = !r.querySelector(".card:not([hidden])");
    }
    document.getElementById("shown").textContent =
      on.status || on.kind ? `Showing ${n} of ${cards.length}` : "";
  };
  bar.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    const { group, value } = b.dataset;
    on[group] = on[group] === value ? null : value;
    for (const x of bar.querySelectorAll(`[data-group=${group}]`)) {
      x.setAttribute("aria-pressed", String(x.dataset.value === on[group]));
    }
    show();
  });
  bar.hidden = false;
})();
