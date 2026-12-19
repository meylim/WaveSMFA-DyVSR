(() => {
  const film = $('film'), time = $('time'), play = $('play');
  const rate = 24;
  let source = opts.get('res') === '1080' ? '1080' : '540';
  let mode = ['in','bi','wave'].includes(opts.get('view')) ? opts.get('view') : 'wave';
  let frame = 0; // The poster is independent of the playback position.
  let playing = false, loading = false;
  const labels = { in: 'Input', bi: 'Bicubic', wave: 'Wave' };

  function updateTrack() {
    const wave = source === '540' ? 'Wave ×4' : 'Wave ×2';
    $('resolution').value = source;
    $('mode').value = mode;
    $('mode').options[2].textContent = wave;
    document.querySelector('[data-mode=wave]').textContent = wave;
    for (const button of document.querySelectorAll('[data-source]'))
      button.setAttribute('aria-pressed', String(button.dataset.source === source));
    for (const button of document.querySelectorAll('[data-mode]'))
      button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
    $('track').textContent = (mode === 'wave' ? wave : labels[mode]) + '  /  ' +
      source + 'p' + (mode === 'in' ? '' : ' → 4K');
  }

  function displayFrame() {
    time.value = frame;
    time.setAttribute('aria-valuetext', 'Frame ' + (frame + 1) + ' of 192');
    $('clock').textContent = (frame / rate).toFixed(2) + ' / 8 s';
    $('clock').title = 'Frame ' + (frame + 1) + ' of 192';
  }

  function updateButtons() {
    play.setAttribute('aria-label', playing ? 'Pause' : 'Play');
    $('icon').setAttribute('d', playing ? 'M5 3H10V21H5ZM14 3H19V21H14Z' : 'M6 3L21 12 6 21Z');
  }

  function resume() {
    if (!playing) return;
    film.play().catch(error => {
      if (error.name === 'AbortError') return;
      playing = false;
      updateButtons();
      $('loading').textContent = 'Playback paused. Press play or use the 720p preview.';
    });
  }

  function load() {
    loading = true;
    film.pause();
    updateTrack();
    $('loading').textContent = 'Loading ' + $('track').textContent;
    film.preload = 'auto';
    film.src = 'film/' + mode + source + '.mp4';
    updateButtons();
  }

  film.onloadedmetadata = () => {
    if (frame !== 0) film.currentTime = frame / rate;
  };
  film.oncanplay = () => {
    if (film.seeking || film.readyState < 3) return;
    $('loading').textContent = '';
    if (loading) {
      loading = false;
      resume();
    }
  };
  film.onerror = () => {
    playing = loading = false;
    updateButtons();
    $('loading').textContent = 'Video unavailable. Try another view or the 720p preview.';
  };
  film.onwaiting = () => {
    if (!loading && playing) $('loading').textContent = 'Buffering…';
  };
  function position() {
    return Math.min(191, Math.floor(film.currentTime * rate + 0.0001));
  }
  function change(resolution, view) {
    if (source === resolution && mode === view && film.src && !film.error) return;
    if (playing && !loading) frame = position();
    source = resolution;
    mode = view;
    displayFrame();
    load();
  }
  function toggle() {
    playing = !playing;
    if (!film.getAttribute('src') || film.error) load();
    else if (!playing) {
      film.pause();
      if (!loading) frame = position();
      displayFrame();
    } else if (!loading) resume();
    updateButtons();
  }
  function seek(target) {
    frame = Math.min(191, Math.max(0, target));
    displayFrame();
    if (!film.getAttribute('src') || film.error) load();
    else if (film.readyState >= 1) film.currentTime = frame / rate;
  }
  film.ontimeupdate = () => {
    if (playing && !loading && !film.seeking) {
      frame = position();
      displayFrame();
    }
  };
  time.oninput = () => seek(Number(time.value));
  $('resolution').onchange = e => change(e.target.value, mode);
  $('mode').onchange = e => change(source, e.target.value);
  for (const b of document.querySelectorAll('[data-mode]'))
    b.onclick = () => change(source, b.dataset.mode);
  for (const b of document.querySelectorAll('[data-source]'))
    b.onclick = () => change(b.dataset.source, mode);
  play.onclick = film.onclick = toggle;
  $('video-reset').onclick = () => {
    playing = false;
    film.pause();
    if (!loading) $('loading').textContent = '';
    seek(0);
    updateButtons();
  };
  $('full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if ($('cinema').requestFullscreen) await $('cinema').requestFullscreen();
      else if (film.webkitEnterFullscreen) film.webkitEnterFullscreen();
      else throw new Error();
    } catch { $('loading').textContent = 'Full screen unavailable on this device.'; }
  };
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.target.matches('input,select,a') ||
        $('cinema').getBoundingClientRect().bottom < 100) return;
    if (e.code === 'Space' && !e.target.matches('button')) {
      e.preventDefault();
      toggle();
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault();
      if (playing) toggle();
      seek(frame + (e.key === 'ArrowRight' ? 1 : -1));
    }
  });
  updateTrack();
  updateButtons();
  displayFrame();
  if (source !== "540" || mode !== "wave") load();
})();
