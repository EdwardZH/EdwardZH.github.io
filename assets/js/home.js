// 首页交互：学术指标实时刷新 + 滚动淡入。
(function () {
  var REPO = 'EdwardZH/EdwardZH.github.io';
  var BRANCH = 'google-scholar-stats';
  var sources = [
    'https://cdn.jsdelivr.net/gh/' + REPO + '@' + BRANCH + '/gs_data.json',
    'https://raw.githubusercontent.com/' + REPO + '/' + BRANCH + '/gs_data.json'
  ];

  function fmt(value) {
    var number = Number(value);
    if (!isFinite(number) || number <= 0) return null;
    return number.toLocaleString('en-US');
  }

  function stampOf(value) {
    var text = String(value || '').replace(' ', 'T');
    var date = new Date(text);
    return isNaN(date) ? null : date.getTime();
  }

  function paint(data) {
    if (!data) return;
    var stamp = document.querySelector('[data-gs="updated"]');
    // 线上 JSON 可能比页面内置的兜底数据更旧（抓取任务失败时就会这样），旧于页面数据就忽略。
    var serverStamp = stamp ? stampOf(stamp.getAttribute('data-date')) : null;
    var remoteStamp = stampOf(data.updated);
    if (serverStamp && remoteStamp && remoteStamp < serverStamp) return;

    var pairs = { citedby: data.citedby, hindex: data.hindex, i10index: data.i10index };
    Object.keys(pairs).forEach(function (key) {
      var node = document.querySelector('[data-gs="' + key + '"]');
      var text = fmt(pairs[key]);
      if (node && text) node.textContent = text;
    });
    if (stamp && data.updated && remoteStamp) {
      var date = new Date(remoteStamp);
      stamp.textContent = date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    }
  }

  function load(index) {
    if (index >= sources.length) return;
    fetch(sources[index], { cache: 'no-store' })
      .then(function (response) {
        if (!response.ok) throw new Error('bad status');
        return response.json();
      })
      .then(paint)
      .catch(function () { load(index + 1); });
  }

  // 先把服务端渲染的原始数字统一成带千分位的格式，再决定要不要用线上数据覆盖。
  ['citedby', 'hindex', 'i10index'].forEach(function (key) {
    var node = document.querySelector('[data-gs="' + key + '"]');
    if (!node) return;
    var text = fmt(String(node.textContent).replace(/,/g, ''));
    if (text) node.textContent = text;
  });

  var initialStamp = document.querySelector('[data-gs="updated"]');
  if (initialStamp) {
    var initialDate = stampOf(initialStamp.getAttribute('data-date'));
    if (initialDate) {
      initialStamp.textContent = new Date(initialDate).toLocaleDateString('en-US', {
        year: 'numeric', month: 'short', day: 'numeric'
      });
    }
  }

  if (document.querySelector('[data-gs]')) load(0);

  // 首屏之外的区块淡入；禁用动画时直接显示。
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var targets = document.querySelectorAll('.home h1, .home h2, .home ul, .home .paper-box, .home p');
  if (reduce || !('IntersectionObserver' in window)) {
    targets.forEach(function (node) { node.classList.add('revealed'); });
    return;
  }
  targets.forEach(function (node) { node.classList.add('reveal'); });
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('revealed');
        observer.unobserve(entry.target);
      }
    });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
  targets.forEach(function (node) { observer.observe(node); });
})();
