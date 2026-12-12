// 박람회: 학번을 넣으면 배정 작품 3편을 보여 준다. 학번은 기기 밖으로 보내지 않는다(해시로만 찾음).
(function () {
  var form = document.getElementById("fairForm");
  var input = document.getElementById("fsid");
  var msg = document.getElementById("fairMsg");
  var out = document.getElementById("fairOut");
  var cardsEl = document.getElementById("fairCards");
  var data = null;

  function hex(buf) { return Array.prototype.map.call(new Uint8Array(buf), function (b) { return b.toString(16).padStart(2, "0"); }).join(""); }
  function done() { try { return JSON.parse(localStorage.getItem("asg-done") || "{}"); } catch (e) { return {}; } }
  function card(id) {
    var w = data.w[id];
    var a = document.createElement("a");
    a.className = "card u" + w.u + (done()[id] ? " done" : "");
    a.href = "../works/" + id + "/index.html";
    a.innerHTML = '<span class="thumb u' + w.u + '"><span class="ph" aria-hidden="true"></span></span><span class="card-b"><span class="card-id"></span><span class="card-t"></span><span class="card-s"></span></span>';
    a.querySelector(".card-id").textContent = "작품 " + id;
    a.querySelector(".card-t").textContent = w.t;
    a.querySelector(".card-s").textContent = w.s;
    var img = new Image();
    img.onload = function () { var ph = a.querySelector(".ph"); ph.replaceWith(img); };
    img.alt = ""; img.width = 320; img.height = 180;
    img.src = "../thumbs/" + id + ".webp";
    return a;
  }

  async function show(sid) {
    if (!data) data = await fetch("../data/fair.json", { cache: "no-cache" }).then(function (r) { return r.json(); });
    var h = hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(window.FAIR_SALT + sid))).slice(0, 16);
    var ids = data.a[h];
    if (!ids) { out.hidden = true; msg.textContent = "배정 목록에 없는 학번입니다. 다시 확인해 주세요."; msg.classList.add("err"); return; }
    msg.textContent = ""; msg.classList.remove("err");
    cardsEl.innerHTML = "";
    ids.forEach(function (id) { cardsEl.appendChild(card(id)); });
    out.hidden = false;
    try { sessionStorage.setItem("asg-sid", sid); } catch (e) {}
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var sid = input.value.trim();
    if (!/^1[1-5][0-9]{2}$/.test(sid)) { msg.textContent = "학번을 네 자리 숫자로 적어 주세요."; msg.classList.add("err"); return; }
    show(sid).catch(function () { msg.textContent = "배정 목록을 불러오지 못했습니다."; msg.classList.add("err"); });
  });
  try { var s = sessionStorage.getItem("asg-sid"); if (s) { input.value = s; show(s); } } catch (e) {}
})();
