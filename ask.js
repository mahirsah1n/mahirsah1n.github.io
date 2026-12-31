// One question at a time. Without this script every answer and passage is simply on the page.
(function () {
  var answers = document.querySelectorAll('.answer'), menu = document.querySelectorAll('.questions a');
  document.documentElement.classList.add('js');

  function toggle(mark, open) {
    var passage = document.getElementById(mark.hash.slice(1));
    mark.setAttribute('aria-expanded', open);
    passage.classList.toggle('on', open);
  }
  function show(id) {
    var found = false;
    answers.forEach(function (a) { var on = a.id === id; a.classList.toggle('on', on); found = found || on; });
    if (!found) { id = answers[0].id; answers[0].classList.add('on'); }
    menu.forEach(function (a) { if (a.hash === '#' + id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    return found;
  }

  answers.forEach(function (answer) {
    answer.querySelectorAll('.mark').forEach(function (mark, i) {
      mark.setAttribute('role', 'button');
      mark.setAttribute('aria-controls', mark.hash.slice(1));
      toggle(mark, i === 0);
      mark.addEventListener('click', function (e) { e.preventDefault(); toggle(mark, mark.getAttribute('aria-expanded') !== 'true'); });
      mark.addEventListener('keydown', function (e) { if (e.key === ' ') { e.preventDefault(); mark.click(); } });
    });
  });
  menu.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var id = a.hash.slice(1), answer = document.getElementById(id);
      show(id);
      history.replaceState(null, '', '#' + id);
      if (answer.getBoundingClientRect().top < 0 || answer.getBoundingClientRect().top > innerHeight * .6) answer.scrollIntoView();
    });
  });
  if (show(location.hash.slice(1))) document.getElementById(location.hash.slice(1)).scrollIntoView();
  addEventListener('hashchange', function () { if (document.getElementById(location.hash.slice(1)) && location.hash !== '#questions') show(location.hash.slice(1)); });
})();
