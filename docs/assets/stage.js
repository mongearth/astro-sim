// 1280x720 시뮬레이션을 화면 폭에 맞춰 축소·확대하고, 전체 화면을 처리한다.
(function () {
  var stage = document.getElementById("stage");
  var frame = document.getElementById("sim");
  var fsBtn = document.getElementById("fs");
  if (!stage || !frame) return;

  function fit() {
    var full = document.fullscreenElement === stage;
    var w = full ? window.innerWidth : stage.clientWidth;
    var h = full ? window.innerHeight : stage.clientHeight;
    var s = Math.min(w / 1280, h / 720);
    var x = full ? (w - 1280 * s) / 2 : 0;
    var y = full ? (h - 720 * s) / 2 : 0;
    frame.style.transform = "translate(" + x + "px," + y + "px) scale(" + s + ")";
  }
  window.addEventListener("resize", fit);
  document.addEventListener("fullscreenchange", function () {
    fit();
    if (fsBtn) fsBtn.textContent = document.fullscreenElement ? "전체 화면 끝내기" : "전체 화면";
  });
  if (window.ResizeObserver) new ResizeObserver(fit).observe(stage);
  fit();

  if (fsBtn) {
    if (!stage.requestFullscreen) { fsBtn.hidden = true; return; }
    fsBtn.addEventListener("click", function () {
      if (document.fullscreenElement) document.exitFullscreen();
      else stage.requestFullscreen().catch(function () {});
    });
  }
})();
