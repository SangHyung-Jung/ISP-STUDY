# ISP Research Atlas

모바일 영상 복원과 AI ISP의 발전 방향을 살펴보는 한국어 연구 자료입니다. 개발 제안과 상세 연구 근거를 구분해 제공합니다.

2026년 11월 29일 보고 구조를 전면 재작성했습니다. **동영상 줌 화질 복원**을 우선 추천안으로 설명하고, 카메라별 흐림 복원은 별도 대안으로 구분합니다. 이는 공개 연구와 팀 조건에 따른 추천이며 실측 비교를 완료한 결정은 아닙니다.

- `index.html`, `report.html`: 무엇을 개발할지, 왜 우리 팀이 해야 하는지, 판단받을 내용
- `report-proposal.html`: 문제 장면, 동작 원리, 기존 업무와의 차이, 성공 기준
- `report-strategy.html`: 첫 제품에서 여러 카메라·장면 기억·로봇으로의 발전 근거
- `report-data.html`: Blender·소량 실측·독립 평가와 개발 준비
- `report-options.html`: 별도 대안과 보류 후보의 위치
- `report-evidence.html`, `paper-*.html`: 연구 근거와 논문 19편 상세
- `report-engineering.html`, `report-review.html`: 구현 상세와 검토 이력 부록
- `report-brief.html`, `isp-strategy-review.pdf`: 보고용 본문과 PDF
- `report-full.html`: 기술 부록·논문까지 포함한 전체 자료
- `library.html`: 이전 10개 연구 주제 보관 자료

보고서의 실제 논문 그림은 확인된 이용 조건에 따라 출처·저자·라이선스·편집 범위를 표기합니다. 재배포 조건이 확인되지 않은 그림은 원문 해당 페이지에 연결합니다. 원문 수치를 다시 그린 도표, 자체 작성 개념도, 실제 연구 결과 이미지는 구분됩니다. 논문을 읽고 검증한 것과 모델을 재실행한 재현 실험은 다릅니다.

## 열기

`index.html`을 브라우저에서 열거나 다음 명령으로 로컬 서버를 실행합니다.

```sh
python3 -m http.server 8000
```

## 수정과 빌드

Python 3.9 이상이 필요합니다. 외부 Python 패키지는 사용하지 않습니다.

```sh
python3 build.py
```

- `data/`: 주제별 설명과 발전 경로의 연구 근거
- `build.py`, `paths_content.py`: 정적 HTML 생성
- `management.py`, `reports.py`, `data/management_data.json`, `data/report_*.json`: 의사결정 보고서·논문 검증 자료·생성기
- `assets/`: 스타일과 상호작용
- `path-a.html`, `path-b.html`, `path-c.html`: 발전 경로별 독립 페이지

공개 연구의 결과와 제품 설계 제안을 구분합니다. 시각화는 설명용 개념도이며 실제 모델 출력이나 측정 성능이 아닙니다. 기업의 공식 로드맵을 나타내는 자료가 아닙니다.

## 편집 원칙

- 긴 본문은 핵심 요약 → 도식 → 상세 설명 → 근거 순서로 읽을 수 있게 구성합니다.
- 개념도는 직접 작성한 SVG와 Canvas입니다. 외부 블로그의 이미지나 디자인 자산을 복제하지 않습니다.
- UI 참고: [토스 테크](https://toss.tech/), [GitHub Engineering](https://github.blog/engineering/), [Stripe Blog](https://stripe.com/blog). 글 중심의 정보 위계와 읽기 흐름을 참고했습니다.
- 키보드 검색: `Ctrl+K` 또는 `Cmd+K`. `Esc`로 닫습니다.
- 본문은 JavaScript 없이도 읽을 수 있습니다. 검색·비교·상호작용 도식에는 JavaScript가 필요합니다.

## 검증

```sh
python3 build.py
python3 check.py
```

외부 런타임 라이브러리, 추적 스크립트, 웹 폰트를 사용하지 않습니다. GitHub Pages에서 저장소 루트를 정적 사이트로 제공할 수 있습니다.
