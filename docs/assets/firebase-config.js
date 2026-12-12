// Firebase 웹 설정값. Firebase 콘솔 > 프로젝트 설정 > 내 앱(웹)의 firebaseConfig를 그대로 붙여 넣는다.
// 이 값은 웹페이지에 공개되는 것이 정상이며, 실제 보호는 Firestore 보안 규칙이 맡는다.
// 값이 비어 있으면 좋아요·댓글 칸은 "준비 중"으로 표시된다.
export const firebaseConfig = null;

// 박람회 기간(이 날짜 전까지 학번을 적은 댓글은 바로 공개, 이후에는 교사 승인 후 공개)
// Firestore 규칙의 날짜와 같게 맞춘다.
export const FAIR_END = "2026-12-19T00:00:00+09:00";
