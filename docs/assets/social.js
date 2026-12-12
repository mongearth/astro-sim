// 좋아요와 댓글(Firestore). 컬렉션 이름은 별샘 사이트 자료와 섞이지 않게 asg_ 로 시작한다.
import { firebaseConfig, FAIR_END } from "./firebase-config.js";

const box = document.getElementById("social");
const likeBtn = document.getElementById("like");
const likeN = document.getElementById("likeN");
const form = document.getElementById("cform");
const msg = document.getElementById("cmsg");
const list = document.getElementById("clist");
const workId = box && box.dataset.work;

function say(t, err) { msg.textContent = t; msg.classList.toggle("err", !!err); }
function store(key, fn) {
  try { const v = JSON.parse(localStorage.getItem(key) || "{}"); const r = fn(v); localStorage.setItem(key, JSON.stringify(v)); return r; } catch (e) { return null; }
}
const fairOpen = () => Date.now() < Date.parse(FAIR_END);

function renderComments(items) {
  list.innerHTML = "";
  if (!items.length) { list.innerHTML = '<li class="muted">아직 피드백이 없습니다. 첫 피드백을 남겨 주세요.</li>'; return; }
  for (const c of items) {
    const li = document.createElement("li");
    const meta = document.createElement("div");
    meta.className = "cmeta";
    const kind = document.createElement("span");
    kind.className = "kind";
    kind.textContent = c.kind || "피드백";
    meta.append(kind, document.createTextNode("익명 · " + (c.createdAt ? new Date(c.createdAt.seconds * 1000).toLocaleDateString("ko-KR", { month: "long", day: "numeric" }) : "방금")));
    const body = document.createElement("div");
    body.textContent = c.text;
    li.append(meta, body);
    list.append(li);
  }
}

async function main() {
  if (!box) return;
  if (!firebaseConfig) {
    list.innerHTML = '<li class="muted">좋아요와 피드백 기능은 준비 중입니다.</li>';
    form.querySelector("button").disabled = true;
    return;
  }
  const V = "10.12.2";
  const { initializeApp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`);
  const fs = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`);
  const app = initializeApp(firebaseConfig, "asg");
  const db = fs.getFirestore(app);

  // 좋아요
  const likeRef = fs.doc(db, "asg_likes", workId);
  const liked = () => !!store("asg-liked", (v) => v[workId]);
  async function loadLikes() {
    try { const s = await fs.getDoc(likeRef); likeN.textContent = s.exists() ? s.data().count : 0; } catch (e) { likeN.textContent = "0"; }
  }
  likeBtn.setAttribute("aria-pressed", liked() ? "true" : "false");
  likeBtn.disabled = liked();
  await loadLikes();
  likeBtn.addEventListener("click", async () => {
    if (liked()) return;
    likeBtn.disabled = true;
    try {
      await fs.runTransaction(db, async (tx) => {
        const s = await tx.get(likeRef);
        if (s.exists()) tx.update(likeRef, { count: s.data().count + 1 });
        else tx.set(likeRef, { count: 1 });
      });
      store("asg-liked", (v) => { v[workId] = 1; });
      likeBtn.setAttribute("aria-pressed", "true");
      await loadLikes();
    } catch (e) { likeBtn.disabled = false; }
  });

  // 댓글 목록
  async function loadComments() {
    try {
      const q = fs.query(fs.collection(db, "asg_comments"), fs.where("workId", "==", workId), fs.where("status", "==", "public"));
      const snap = await fs.getDocs(q);
      const items = snap.docs.map((d) => d.data()).sort((a, b) => (b.createdAt?.seconds || 9e12) - (a.createdAt?.seconds || 9e12));
      renderComments(items);
    } catch (e) {
      list.innerHTML = '<li class="muted">피드백을 불러오지 못했습니다.</li>';
    }
  }
  await loadComments();

  // 댓글 쓰기
  const sidInput = form.querySelector("[name=sid]");
  if (!fairOpen()) sidInput.closest("label").querySelector("small").textContent = "선택. 적지 않으면 선생님 확인 뒤 공개됩니다";
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const text = form.text.value.trim();
    const sid = form.sid.value.trim();
    const kind = form.kind.value;
    if (text.length < 5) return say("다섯 글자 이상 적어 주세요.", true);
    if (sid && !/^1[1-5][0-9]{2}$/.test(sid)) return say("학번을 네 자리 숫자로 적어 주세요.", true);
    const publicNow = !!sid && fairOpen();
    const btn = form.querySelector("button");
    btn.disabled = true;
    say("보내는 중…");
    try {
      const ref = fs.doc(fs.collection(db, "asg_comments"));
      const batch = fs.writeBatch(db);
      batch.set(ref, { workId, kind, text, name: "익명", status: publicNow ? "public" : "pending", createdAt: fs.serverTimestamp() });
      batch.set(fs.doc(db, "asg_commentAuthors", ref.id), { sid: sid || "", workId, createdAt: fs.serverTimestamp() });
      await batch.commit();
      form.text.value = "";
      if (sid) store("asg-done", (v) => { v[workId] = 1; });
      say(publicNow ? "고맙습니다. 피드백이 등록되었습니다." : "고맙습니다. 선생님 확인 뒤 공개됩니다.");
      if (publicNow) await loadComments();
    } catch (e) {
      say("등록하지 못했습니다. 잠시 뒤 다시 시도해 주세요.", true);
    } finally { btn.disabled = false; }
  });
}

main().catch(() => { if (list) list.innerHTML = '<li class="muted">좋아요와 피드백 기능을 불러오지 못했습니다.</li>'; });
