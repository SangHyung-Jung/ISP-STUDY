# ISP Research Atlas

모바일 영상 복원과 AI ISP의 발전 방향을 살펴보는 한국어 연구 자료입니다. 10개 주제와 3개 발전 경로를 독립 페이지로 제공합니다.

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
