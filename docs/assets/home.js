// 첫 화면 작품 찾기, 박람회에서 피드백을 남긴 작품 표시
(function () {
  var q = document.getElementById("q");
  var qn = document.getElementById("qn");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card[data-q]"));
  var topics = Array.prototype.slice.call(document.querySelectorAll(".topic"));
  var subs = Array.prototype.slice.call(document.querySelectorAll(".sub"));
  var units = Array.prototype.slice.call(document.querySelectorAll(".unit"));

  var done = {};
  try { done = JSON.parse(localStorage.getItem("asg-done") || "{}"); } catch (e) {}
  cards.forEach(function (c) {
    var id = (c.getAttribute("href").match(/works\/([0-9]{2}-[0-9]+)\//) || [])[1];
    if (id && done[id]) c.classList.add("done");
  });

  if (!q) return;
  function run() {
    var v = q.value.trim().toLowerCase();
    var terms = v.split(/\s+/).filter(Boolean);
    var n = 0;
    cards.forEach(function (c) {
      var hit = terms.every(function (t) { return c.dataset.q.indexOf(t) >= 0; });
      c.hidden = !hit;
      if (hit) n++;
    });
    [topics, subs, units].forEach(function (list) {
      list.forEach(function (el) { el.hidden = !el.querySelector(".card:not([hidden])"); });
    });
    qn.textContent = terms.length ? n + "편" : "";
  }
  q.addEventListener("input", run);
})();
