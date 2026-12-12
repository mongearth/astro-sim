# 행성우주과학 탐구 시뮬레이션

고등학교 행성우주과학 교과의 소주제 32개에 맞춰 학생들이 생성형 AI와 함께 만들고 직접 검증한 천문 시뮬레이션 90편을, 교과서 단원 순서로 모은 사이트입니다.

- 공개 사이트: `docs/` 폴더 (GitHub Pages)
- 작품은 학생 이름 없이 작품 번호(소주제 번호-순번)로만 공개합니다.
- 이용 조건: CC BY-NC 4.0 (출처 표시, 비영리)

## 다시 만들기 (교사용)

```
python -I tools/build_data.py   # 학생 원자료 -> data/*.json, docs/sims/ (교사 PC에서만)
python -I tools/assign_fair.py  # 박람회 배정
python -I tools/build_site.py   # data -> docs/
```

학번과 작품 번호 대응표, 배정표는 이 저장소에 넣지 않고 교사 폴더에만 둡니다.
