// Scenes: [data-at=n] gets .on from step n (until step data-until, if set); loops while visible.
document.documentElement.classList.add('js');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('.scene').forEach(scene => {
  const items = [...scene.querySelectorAll('[data-at]')];
  const last = Math.max(...items.map(i => +i.dataset.at));
  const ms = +scene.dataset.ms || 1000, hold = +scene.dataset.hold || 4000;
  let step = 0, timer = null;
  const render = () => items.forEach(i => i.classList.toggle('on', +i.dataset.at <= step && !(i.dataset.until && step >= +i.dataset.until)));
  if (reduce) { step = last; render(); return; }
  const tick = () => {
    step = step >= last ? 0 : step + 1;
    render();
    timer = setTimeout(tick, step === last ? hold : step === 0 ? 700 : ms);
  };
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !timer) timer = setTimeout(tick, 400);
    else if (!e.isIntersecting && timer) { clearTimeout(timer); timer = null; }
  }, { threshold: 0.3 }).observe(scene);
});
