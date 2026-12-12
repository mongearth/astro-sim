// Firebase 웹 설정값(별샘 프로젝트 bss-astronomy-2026). 웹페이지에 공개되는 것이 정상이며,
// 실제 보호는 Firestore 보안 규칙(firebase/asg-rules.txt)이 맡는다.
export const firebaseConfig = {
  apiKey: "AIzaSyApXaG_rT0-veZzozy3Wtns2IGHZqDOYXc",
  authDomain: "bss-astronomy-2026.firebaseapp.com",
  projectId: "bss-astronomy-2026",
  storageBucket: "bss-astronomy-2026.firebasestorage.app",
  messagingSenderId: "1054853511225",
  appId: "1:1054853511225:web:c95e38bac3512d815b75e8",
};

// 박람회 기간(이 날짜 전까지 학번을 적은 댓글은 바로 공개, 이후에는 교사 승인 후 공개)
// Firestore 규칙의 timestamp.value(1797606000000)와 같은 시각이다.
export const FAIR_END = "2026-12-19T00:00:00+09:00";
