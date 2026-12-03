// 首页交互：学术指标数字滚动 + 引用趋势 sparkline + 线上数据刷新 + 滚动淡入。
(function () {
  var REPO = 'EdwardZH/EdwardZH.github.io';
  var BRANCH = 'google-scholar-stats';
  var sources = [
    'https://cdn.jsdelivr.net/gh/' + REPO + '@' + BRANCH + '/gs_data.json',
    'https://raw.githubusercontent.com/' + REPO + '/' + BRANCH + '/gs_data.json'
  ];
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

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

  function niceDate(value) {
    var stamp = stampOf(value);
    if (!stamp) return null;
    return new Date(stamp).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  }

  /* 数字从 0 滚到目标值，900ms，缓出；不做动画时直接落定。 */
  function countUp(node, target) {
    if (!node || !isFinite(target) || target <= 0) return;
    if (reduce) {
      node.textContent = target.toLocaleString('en-US');
      return;
    }
    var duration = 900;
    var start = null;
    node.dataset.animating = '1';
    function step(now) {
      if (node.dataset.animating !== '1') return; // 期间被线上数据覆盖就停手
      if (start === null) start = now;
      var progress = Math.min((now - start) / duration, 1);
      var eased = 1 - Math.pow(1 - progress, 3);
      node.textContent = Math.round(target * eased).toLocaleString('en-US');
      if (progress < 1) {
        window.requestAnimationFrame(step);
      } else {
        node.textContent = target.toLocaleString('en-US');
        node.dataset.animating = '0';
      }
    }
    window.requestAnimationFrame(step);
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
      var text = fmt(pairs[key]);
      if (!text) return;
      // 同一个指标可能在首屏和正文里各出现一次，两处都要跟着线上数据走
      document.querySelectorAll('[data-gs="' + key + '"]').forEach(function (node) {
        node.dataset.animating = '0';
        node.textContent = text;
      });
    });
    if (stamp && data.updated && remoteStamp) {
      stamp.textContent = niceDate(data.updated);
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

  /* 引用趋势：读仓库里的历史序列，画一条带渐变填充的折线。 */
  function drawSpark() {
    var figure = document.querySelector('.hero-spark');
    if (!figure) return;
    var svg = figure.querySelector('svg');
    var caption = figure.querySelector('figcaption');
    var source = figure.getAttribute('data-history');
    if (!svg || !source) return;

    fetch(source, { cache: 'no-store' })
      .then(function (response) {
        if (!response.ok) throw new Error('bad status');
        return response.json();
      })
      .then(function (points) {
        if (!Array.isArray(points)) return;
        points = points
          .map(function (point) {
            return { date: String(point.date || '').slice(0, 10), value: Number(point.citations) };
          })
          .filter(function (point) { return point.date && isFinite(point.value) && point.value > 0; })
          .sort(function (a, b) { return a.date < b.date ? -1 : 1; });
        if (points.length < 2) return;

        var delta = points[points.length - 1].value - points[0].value;
        var since = niceDate(points[0].date);
        var summary = (delta >= 0 ? '+' : '') + delta.toLocaleString('en-US') +
          ' citations' + (since ? ' since ' + since : '');

        // 只有两个点时画出来就是一条斜线，先只给文字，攒到三天以上再画曲线。
        if (points.length < 3) {
          svg.style.display = 'none';
          if (caption) caption.textContent = summary;
          figure.hidden = false;
          return;
        }

        var W = 250;
        var H = 46;
        var padX = 3;
        var padTop = 7;
        var padBottom = 5;
        var values = points.map(function (point) { return point.value; });
        var min = Math.min.apply(null, values);
        var max = Math.max.apply(null, values);
        var span = max - min || 1;

        var coords = points.map(function (point, index) {
          var x = padX + (index * (W - padX * 2)) / (points.length - 1);
          var y = padTop + (1 - (point.value - min) / span) * (H - padTop - padBottom);
          return [x, y];
        });

        var line = coords.map(function (c, index) {
          return (index ? 'L' : 'M') + c[0].toFixed(1) + ' ' + c[1].toFixed(1);
        }).join(' ');
        var area = line + ' L' + coords[coords.length - 1][0].toFixed(1) + ' ' + H + ' L' + coords[0][0].toFixed(1) + ' ' + H + ' Z';
        var last = coords[coords.length - 1];
        var dots = coords.slice(0, -1).map(function (c) {
          return '<circle cx="' + c[0].toFixed(1) + '" cy="' + c[1].toFixed(1) +
            '" r="1.9" fill="#0f766e" opacity=".45"/>';
        }).join('');

        svg.innerHTML =
          '<defs><linearGradient id="spark-fill" x1="0" y1="0" x2="0" y2="1">' +
          '<stop offset="0%" stop-color="#0f766e" stop-opacity=".28"/>' +
          '<stop offset="100%" stop-color="#0f766e" stop-opacity="0"/>' +
          '</linearGradient></defs>' +
          '<path d="' + area + '" fill="url(#spark-fill)"/>' +
          '<path d="' + line + '" fill="none" stroke="#0f766e" stroke-width="1.6" ' +
          'stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>' +
          dots +
          '<circle cx="' + last[0].toFixed(1) + '" cy="' + last[1].toFixed(1) + '" r="2.6" ' +
          'fill="#fff" stroke="#0f766e" stroke-width="1.6"/>';

        if (caption) caption.textContent = summary;
        figure.hidden = false;
      })
      .catch(function () { /* 拿不到历史就不显示，不影响其它内容 */ });
  }

  // 先把服务端渲染的原始数字统一成带千分位的格式，再决定要不要用线上数据覆盖。
  ['citedby', 'hindex', 'i10index'].forEach(function (key) {
    var nodes = document.querySelectorAll('[data-gs="' + key + '"]');
    if (!nodes.length) return;
    var target = Number(String(nodes[0].textContent).replace(/,/g, ''));
    if (!isFinite(target) || target <= 0) return;
    nodes.forEach(function (node) { node.textContent = '0'; });
    countUp(nodes[0], target);
    // 除首个节点外的位置直接落定，避免两处同时滚动显得跳
    Array.prototype.slice.call(nodes, 1).forEach(function (node) {
      node.textContent = target.toLocaleString('en-US');
    });
  });

  var initialStamp = document.querySelector('[data-gs="updated"]');
  if (initialStamp) {
    var initialDate = stampOf(initialStamp.getAttribute('data-date'));
    if (initialDate) initialStamp.textContent = niceDate(initialStamp.getAttribute('data-date'));
  }

  if (document.querySelector('[data-gs]')) load(0);
  drawSpark();

  // 首屏之外的区块淡入；禁用动画时直接显示。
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
