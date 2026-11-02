(() => {
  const progress = document.querySelector('.home-scroll-progress');
  const bar = progress?.querySelector('.home-scroll-progress__bar');

  if (!progress || !bar) return;

  let framePending = false;

  const updateProgress = () => {
    const scrollableHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progressValue = scrollableHeight > 0
      ? Math.min(100, Math.max(0, (window.scrollY / scrollableHeight) * 100))
      : 0;

    bar.style.transform = `scaleX(${progressValue / 100})`;
    progress.setAttribute('aria-valuenow', String(Math.round(progressValue)));
    framePending = false;
  };

  const scheduleUpdate = () => {
    if (framePending) return;
    framePending = true;
    window.requestAnimationFrame(updateProgress);
  };

  window.addEventListener('scroll', scheduleUpdate, { passive: true });
  window.addEventListener('resize', scheduleUpdate, { passive: true });
  updateProgress();
})();
