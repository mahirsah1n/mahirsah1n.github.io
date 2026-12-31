(function () {
  var hero = document.querySelector('.hero');
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (!calm && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    hero.addEventListener('pointermove', function (e) {
      hero.style.setProperty('--x', (e.clientX / innerWidth * 2 - 1).toFixed(3));
      hero.style.setProperty('--y', (e.clientY / innerHeight * 2 - 1).toFixed(3));
    });
  }

  var cards = document.querySelectorAll('.card');

  // The card that is opened carries its picture over to the essay.
  hero.addEventListener('click', function (e) {
    var card = e.target.closest('.card');
    if (!card) return;
    cards.forEach(function (c) { c.classList.toggle('open', c === card); c.querySelector('img').style.viewTransitionName = ''; });
    if (card.dataset.page) card.querySelector('img').style.viewTransitionName = 'lead';
  });
  addEventListener('pageshow', function () { cards.forEach(function (c) { c.classList.remove('open'); }); });

  // Each row gets arrows only when it holds more cards than fit.
  document.querySelectorAll('.shelf').forEach(function (shelf) {
    var row = shelf.querySelector('.cards'), move = shelf.querySelector('.move'), back = move.children[0], next = move.children[1];
    function state() {
      var room = row.scrollWidth - row.clientWidth;
      move.hidden = room < 8;
      back.disabled = row.scrollLeft < 8;
      next.disabled = row.scrollLeft > room - 8;
    }
    function go(dir) { row.scrollBy({ left: dir * (row.firstElementChild.offsetWidth + 14), behavior: calm ? 'auto' : 'smooth' }); }
    back.addEventListener('click', function () { go(-1); });
    next.addEventListener('click', function () { go(1); });
    row.addEventListener('scroll', state, { passive: true });
    addEventListener('resize', state);
    state();
  });
})();
