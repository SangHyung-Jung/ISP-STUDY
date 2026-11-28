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
