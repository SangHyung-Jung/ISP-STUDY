"""Build the decision report and primary-source dossiers; no external dependencies."""
from html import escape
from pathlib import Path
import json
import re

E = lambda x: escape(str(x), quote=True)


def read(root, name, fallback):
    p = root / 'data' / name
    return json.loads(p.read_text()) if p.exists() else fallback


def prose(x):
    if x is None or x == '':
        return ''
    if isinstance(x, list):
        return '<ul>' + ''.join('<li>' + inline(i) + '</li>' for i in x) + '</ul>'
    if isinstance(x, dict):
        return '<dl class="r-keyvalue">' + ''.join('<div><dt>' + E(k) + '</dt><dd>' + prose(v) + '</dd></div>' for k, v in x.items()) + '</dl>'
    return ''.join('<p>' + inline(p) + '</p>' for p in str(x).split('\n\n') if p.strip())


def inline(x):
    if not isinstance(x, (str, int, float)):
        return prose(x)
    value = E(x)
    # Source-supplied Markdown links, escaped before inserting a controlled anchor.
    value = re.sub(r'\[([^\]]+)\]\((https://[^\s)]+)\)', r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', value)
    value = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', value)
    return value


def table(headers, rows, caption=''):
    return '<div class="r-table-wrap"><table class="r-table">' + (f'<caption>{E(caption)}</caption>' if caption else '') + '<thead><tr>' + ''.join(f'<th scope="col">{E(h)}</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + prose(c) + '</td>' for c in row) + '</tr>' for row in rows) + '</tbody></table></div>'


def section(ident, title, body):
    return f'<section class="r-section" id="{E(ident)}"><h2>{E(title)}</h2>{body}</section>'


def note(text, warning=False):
    return f'<div class="r-callout{" warn" if warning else ""}">{prose(text)}</div>'


def nav(active):
    entries = [('index','소개'),('report','줌 복원'),('proposal-optics','흐림 복원'),('proposal-hdr','역광 복원'),('proposal-flicker','LED 띠'),('proposal-reflection','반사 제거'),('proposal-flare','빛 번짐'),('proposal-lighting','조명 조정'),('proposal-multicam','다중 카메라'),('proposal-memory','장면 기억'),('proposal-interpolation','중간 영상'),('proposal-aiisp','처리 공동학습'),('proposal-blender','가상촬영 DB'),('report-evidence','연구 근거')]
    zoom_pages = {'report','report-proposal','report-strategy','report-data','report-options','report-brief'}
    selected = 'report' if active in zoom_pages else active
    links = ''.join(f'<a href="{k}.html"' + (' aria-current="page"' if k == selected else '') + f'>{v}</a>' for k,v in entries)
    sub = ''
    if active in zoom_pages:
        sub = '<div class="r-subnav"><span>줌 복원 상세</span>' + ''.join(f'<a href="{k}.html"' + (' aria-current="page"' if k == active else '') + f'>{v}</a>' for k,v in [('report','제안 요약'),('report-proposal','개발 내용'),('report-strategy','발전 방향'),('report-data','개발 준비')]) + '<a href="isp-strategy-review.pdf" download>줌 보고용 PDF</a></div>'
    return '<nav class="r-nav" aria-label="개발 주제"><div class="r-nav-inner p-tabs">'+links+'</div>'+sub+'</nav>'


def page(root, name, title, deck, sections, active=None, metadata='2026.11.29 · 공개 연구·현재 개발 조건 검토'):
    outline = '<aside class="r-aside"><nav aria-label="이 페이지 목차"><strong>이 페이지에서</strong>' + ''.join(f'<a href="#{E(i)}">{E(t)}</a>' for i, t, _ in sections) + '</nav></aside>'
    body = ''.join(section(i, t, b) for i, t, b in sections)
    display_title = title.removeprefix('Exynos Visual Solution: ')
    html = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Exynos Visual Solution 기술 전략 검토: 원문 논문, 제품 가설, 실측 DB, 구현 조건과 의사결정 게이트."><meta name="color-scheme" content="light"><title>{E(title)} · ISP Strategy Review</title><link rel="icon" href="assets/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/report.css?v=0.5"><script src="assets/report.js?v=0.5" defer></script></head><body class="report"><a class="r-skip" href="#main">본문으로 이동</a><header class="r-top"><div class="r-top-inner"><a class="r-brand" href="index.html">ISP STRATEGY REVIEW</a><div class="r-edition">개발 방향 제안 · 2026년 11월</div></div></header>{nav(active or name)}<main class="r-main" id="main" tabindex="-1"><header class="r-cover"><p class="r-kicker">Exynos Visual Solution · 신규 개발 제안</p><h1>{E(display_title)}</h1><p class="r-deck">{E(deck)}</p><div class="r-metadata"><span>{E(metadata)}</span><span>제품·투자 승인 전 검토본</span><span>기업 공식 로드맵 아님</span></div></header><div class="r-layout"><div class="r-content">{body}</div>{outline}</div></main><footer class="r-footer"><p>공개 논문과 공식 자료의 결과, 사용자 확인 조건, 본 보고서의 개발 제안을 구분합니다. Exynos에서의 실제 성능·담당 범위·양산 일정은 내부 검증이 필요합니다.</p><a href="report-evidence.html">근거와 검증 범위</a><a href="report-review.html#review">검토 이력</a><a href="report-full.html">근거 포함 전체 자료</a><a href="report-brief.html">줌 보고용 인쇄본</a><button class="r-print" data-report-print>이 주제 인쇄</button><a href="library.html">이전 연구 자료</a></footer></body></html>'''
    (root / (name + '.html')).write_text(html)


def card(title, body, number='', link=''):
    return '<article class="r-card">' + (f'<span class="r-num">{E(number)}</span>' if number else '') + f'<h3>{E(title)}</h3>{prose(body)}' + (f'<a class="r-card-link" href="{E(link)}">상세 검토 읽기</a>' if link else '') + '</article>'


def flow(steps):
    result = '<div class="r-flow" role="list">'
    for s in steps:
        if isinstance(s, str):
            s = {'title': s}
        result += '<div class="r-flow-step" role="listitem"><strong>' + E(s.get('title', '')) + '</strong>' + prose(s.get('body', s.get('asset', ''))) + ('<small><b>진입 조건</b> ' + E(s['gate']) + '</small>' if s.get('gate') else '') + '</div>'
    return result + '</div><p class="r-caption">자체 작성 · 기술 자산의 조건부 재사용 관계. 연도별 출시 일정이나 검증된 성능 도식이 아닙니다.</p>'


def source_list(sources):
    result = '<ol class="r-source-list">'
    for s in sources:
        result += '<li><a href="' + E(s.get('url', '#')) + '" target="_blank" rel="noopener noreferrer">' + E(s.get('title', s.get('id', '원문'))) + '</a>' + prose(s.get('finding', '')) + ('<p><b>해석 한계</b> ' + E(s['limit']) + '</p>' if s.get('limit') else '') + '</li>'
    return result + '</ol>'


def paper_id(p):
    return re.sub('[^a-z0-9-]', '-', str(p.get('id', 'paper')).lower()).strip('-')


def get(p, *keys, default=''):
    for k in keys:
        if p.get(k) is not None and p[k] != '':
            return p[k]
    return default


def figure(p):
    f = p.get('figure')
    if not isinstance(f, dict):
        return ''
    path = f.get('path', f.get('local_path'))
    url = f.get('source_url', p.get('url', ''))
    if path and f.get('license') and f.get('license') != 'source-link-only':
        return f'<figure class="r-source-figure"><img src="{E(path)}" alt="{E(f.get("alt", f.get("caption", p["title"])))}" loading="lazy"><figcaption><b>실제 연구 자료</b> · {E(f.get("caption", ""))}<br>{E(f.get("attribution", ""))}<br><a href="{E(url)}" target="_blank" rel="noopener noreferrer">원출처</a> · {E(f.get("license", ""))}' + (f' · <a href="{E(f["license_url"])}" target="_blank" rel="noopener noreferrer">이용 조건</a>' if f.get('license_url') else '') + ('<br>편집 범위: ' + E(f['changes']) if f.get('changes') else '') + '</figcaption></figure>'
    if url:
        return f'<a class="r-visual-link" href="{E(url)}" target="_blank" rel="noopener noreferrer"><strong>실제 논문 그림을 원문에서 보기</strong><span>{E(f.get("caption", "방법 도식과 실제 정성 결과를 원출처에서 확인할 수 있습니다."))} {E(f.get("page", ""))}</span></a><p class="r-caption">재배포 허용이 확인되지 않은 그림은 복제하지 않고 원문에 연결했습니다. 설명용 합성 이미지를 실험 결과로 대체하지 않습니다.</p>'
    return ''


def render_paper(root, p):
    pid = paper_id(p)
    meta = ' · '.join(str(x) for x in [p.get('venue'), p.get('year'), '원문 검토'] if x)
    source = '<p><a href="' + E(p.get('url', p.get('paper_url', '#'))) + '" target="_blank" rel="noopener noreferrer">논문 원문 열기</a></p>'
    fields = [
        ('해결한 문제', get(p, 'problem', 'question', 'source_type', 'our_use')),
        ('방법과 새 기여', get(p, 'method', 'approach')),
        ('입력·출력 및 기준 시각', get(p, 'inputs', 'input_output', 'input') + ('\n\n출력: ' + p['output'] if isinstance(p.get('output'), str) else '')),
        ('학습 데이터·정답', get(p, 'training_data', 'training', 'dataset')),
        ('평가 데이터·비교 기준', get(p, 'evaluation', 'evaluation_data')),
        ('실행 장비·지연·정밀도', get(p, 'hardware', 'runtime')),
        ('보고된 결과', get(p, 'results', 'quantitative', 'result')),
    ]
    method = '<dl class="r-keyvalue">' + ''.join('<div><dt>' + E(k) + '</dt><dd>' + prose(v or '해당 세부 항목은 이번 검토에서 확인되지 않았습니다. 성능 판단의 전제로 사용하지 않습니다.') + '</dd></div>' for k, v in fields) + '</dl>'
    limits = note(get(p, 'limitations', 'limits', default='실제 Exynos 지속 영상 경로의 품질·비용은 별도 검증이 필요합니다.'), True)
    use = prose(get(p, 'our_use', 'application', 'relevance')) + '<h3>이 논문만으로 주장할 수 없는 것</h3>' + prose(get(p, 'not_proven', 'not_claim', default='Exynos 구현, 양산 출하, 조직 소유권, 후속 기술로의 자동 전이.'))
    if p.get('decision_test'):
        use += '<h3>팀 적용 여부를 가를 실험 · 본 보고서의 제안</h3>' + prose(p['decision_test'])
    verification = prose(get(p, 'verification', 'verified', 'source_detail'))
    if p.get('source_sections'):
        verification += prose(p['source_sections'])
    if p.get('anchors'):
        verification += '<h3>원문에서 확인한 위치</h3>' + prose(p['anchors'])
    if p.get('sources'):
        verification += source_list(p['sources'])
    for f in p.get('additional_figures', []):
        limits += figure({'title': p['title'], 'url': p.get('url',''), 'figure': f})
    chart_data = read(root, 'report_visuals.json', {})
    charts = ''.join(chart(c, p) for c in chart_data.get('charts', []) if c.get('paper_id') == p['id'])
    sections = [('finding', '이 연구를 검토하는 이유', source + prose(get(p, 'takeaway', 'summary', 'problem', 'our_use', 'source_type')) + figure(p)), ('method', '방법·데이터·실험 조건', method + charts), ('limits', '결과의 한계와 비교 함정', limits), ('application', '우리 팀에 적용할 지점', use), ('verification', '근거 위치와 검증 범위', verification + '<div class="r-related"><a href="report-evidence.html">전체 논문 검증표</a><a href="report-strategy.html">추진 방향과 연결</a></div>')]
    page(root, 'paper-' + pid, p['title'], p.get('subtitle', '연구의 성과와 제품으로 옮기기 위해 추가로 풀어야 할 조건을 분리해 읽습니다.'), sections, 'report-evidence', meta)


def render_reports(root):
    editorial = read(root, 'report_editorial.json', {})
    papers = read(root, 'report_papers.json', [])
    render_data(root)
    (root / 'report-engineering.html').write_text((root / 'report-data.html').read_text())
    render_evidence(root, papers, editorial)
    for p in papers:
        render_paper(root, p)
    from management import render_management
    render_management(root, editorial, papers)
    from portfolio import render_portfolio
    render_portfolio(root, papers)


def chart(c, paper):
    labels, values = c.get('labels', []), c.get('values', [])
    if not values or len(labels) != len(values):
        return ''
    ceiling = max(values) * 1.15
    h = 80 + len(values) * 57
    svg = f'<svg class="r-chart" viewBox="0 0 720 {h}" role="img" aria-label="{E(c["title"])}: ' + E('; '.join(f'{k} {v}' for k, v in zip(labels, values))) + '">'
    svg += '<text x="0" y="23" font-size="17" font-weight="700" fill="#132536">' + E(c['title']) + '</text>'
    for i, (label, value) in enumerate(zip(labels, values)):
        y = 48 + i * 57
        width = 430 * value / ceiling
        svg += f'<text x="0" y="{y+21}" font-size="14" fill="#4a5f71">{E(label)}</text><rect x="185" y="{y}" width="{width:.2f}" height="30" fill="{["#9cb4c6","#2b6e9c","#426d62"][i%3]}"/><text x="{195+width:.2f}" y="{y+21}" font-size="14" font-weight="700" fill="#132536">{value:g}</text>'
    svg += f'<text x="185" y="{h-4}" font-size="13" fill="#526478">0 기준 · {E(c.get("metric",""))}</text></svg>'
    return '<figure class="r-source-figure"><div class="r-chart-wrap">' + svg + '</div><figcaption><b>원문 수치 재도식화</b> · ' + E(c.get('source_locator', '')) + ' · <a href="' + E(paper['url']) + '" target="_blank" rel="noopener noreferrer">원문</a><br>' + E(c.get('note', '')) + '</figcaption></figure>'


def render_data(root):
    detail = read(root, 'report_data_hardware.json', {})
    layers = [
        {'title': '장면 상태', 'body': 'Blender 원자산·광원·재질·궤적·표면 ID·가시성과 난수 시드를 보존한다.'},
        {'title': '관측 과정', 'body': '광학 전달·행별 노출 적분·공간 샘플링·센서 응답·노이즈를 모드별로 결합한다.'},
        {'title': '제품별 정답', 'body': '기준 카메라·시각·노출 구간·선형 값·색/톤 목표와 유효 영역을 정의한다.'},
        {'title': '실영상 판정', 'body': '실측 보정과 개발 장면을 분리하고 봉인한 실제 영상으로 성과를 판단한다.'},
    ]
    db = flow(layers) + note('목표는 “실사처럼 보이는 렌더링을 많이 생성”하는 일이 아니다. 선택한 제품의 실제 실패 원인을 재현하고, 그 데이터로 학습한 모델이 새로운 실제 영상에서도 개선되는지 입증하는 일이다.')
    db += table(['데이터 계층', '보존할 항목', '혼동하면 안 되는 것'], [
        ['장면·기하', '장면/원자산 버전, 미터 단위, 카메라·물체 연속 궤적, 표면 ID, 대응·가시성, flow 방향과 기준 시각', '노출 중 움직임·투명 경계에 단일 순간 flow/depth를 무조건 정답으로 붙이지 않는다.'],
        ['카메라 관측', '센서·모듈·읽기 모드, CFA/binning, 초점, PSF, 노출 시작/끝, 행별 시각, gain, black/white level', '대상 입력 앞단에서 이미 적용한 보정을 합성 과정에서 중복하지 않는다.'],
        ['출력 목표', '기준 시점·좌표계, 순간/노출 적분, 선형 출력과 선호 색·톤 목표, 포화·가림의 감독 제외 마스크', '순간에 선명한 손과 노출 동안 번진 손은 서로 다른 정답이다.'],
        ['출처·불확실성', '실측, 시뮬레이터 내부 GT, 센서 근사, reconstruction pseudo-GT, 교사 예측을 sample/영역별로 기록', '같은 DNG 파일 확장자가 같은 물리적 신뢰도를 뜻하지 않는다.'],
        ['분할·재현성', '장면/인물/원자산/촬영 세션·기기별 분할, calibration과 test 분리, 보류 모듈과 독립 평가', '같은 장면의 다른 카메라·인접 프레임을 train/test로 나누면 누수다.'],
    ])
    calibration = table(['선택할 측정', '식별하는 조건', '첫 제품에서의 사용'], [
        ['공통: 암장·균일광·노출/게인 변화', 'black level, 포화, 신호 의존 노이즈, gain·모드별 응답', '센서 노이즈를 렌더 sampling noise와 분리하고 합성 입력의 유효 범위를 정한다.'],
        ['광학 후보: 점광원·에지·거리·화면 위치', '입력 단계에서의 유효 PSF/전달 대역, 색 경계 오차, 모듈 편차', '순수 렌즈만의 특성인지 센서·샘플링이 포함된 응답인지 명시한다.'],
        ['HDR/융합 후보: 노출별 원관측·움직임', '노출 구간, gain, 포화, 가림·새로 드러난 영역과 정렬 오차', '서로 다른 노출 plane이 실제로 존재·노출되는 모드에서만 사용한다.'],
        ['LED 후보: 구동 파형·행 시간·DC 대조', '주파수/duty/위상, 혼합광, 실제 표시기 점멸과 인공 띠의 차이', '대응 조명이 다른 시각에 찍힌 움직이는 인물은 픽셀 GT로 쓰지 않는다.'],
        ['공통: 별도 실제 실패 평가', '정상 장면 손상, 시간 펌핑, 글자·경계 왜곡, 장시간 상태 오류', '학습이나 생성 조건 탐색에 쓰지 않은 봉인 세트로 채택을 결정한다.'],
    ], '제안된 측정 계약 · 모든 장비·모듈을 한 번에 수집하라는 요구가 아님')
    physical = prose('Cycles의 기본 scene-linear RGB는 센서의 분광 측정과 같지 않다. RGB에 Bayer 배열과 노이즈를 더한 입력은 명시한 조건에서의 근사 RAW다. RGB만으로 원래 스펙트럼과 대상 센서의 전자 수를 유일하게 복구할 수는 없다. Graphics2RAW는 이 간극을 줄이는 공개된 센서·조명 조건 매핑 방법이며, 완전한 가상 센서의 증명이 아니다.')
    physical += source_list([{'title':'Blender Cycles · Units & Colors','url':'https://developer.blender.org/docs/features/cycles/units/'},{'title':'Graphics2RAW · ICCV 2023','url':'https://github.com/SamsungLabs/graphics2raw'},{'title':'Samsung SRA START · Dynamic AI-ISP Training','url':'https://sra.samsung.com/wp-content/uploads/2026/03/2.4_START-CFP-Brief_Training-AI-ISP-Systems-for-Dynamic-Ambiguous-and-Real-World-Capture-Conditions.pdf'}])
    latency = '<div class="r-arch"><div><strong>관측 시간</strong><small>센서 frame ID · 행별 노출 시작/끝 · 참조 프레임 시각</small></div><div><strong>도착 시간</strong><small>RAW / 중간 / 최종 탭별 실제 도착 · fence · 버퍼 준비</small></div><div><strong>추가 처리</strong><small>참조 대기 · NPU/DSP 계산 · 타일 경계 · 상태 read/write</small></div><div><strong>출력 마감</strong><small>같은 원 프레임의 기존 출력 대비 추가 지연 · 프레임 드롭 · 열 상태</small></div></div>'
    latency += note('약 7프레임은 기존 RAW→최종 파이프라인의 지연이다. 모든 신규 솔루션에 7프레임을 다시 더하지 않는다. 반대로 그 7프레임이 전부 사용 가능한 연산 여유라는 뜻도 아니다. 실제 입력 탭과 출력 마감의 의존 그래프를 기준으로 계산한다.')
    latency += table(['분리할 지표','판단 질문'], [['처리 간격 / throughput','요구 FPS를 지속적으로 유지하는가?'],['동일 원 프레임의 증분 지연','기존 출력보다 얼마나 늦어지는가? 미래 입력의 대기시간이 어디에 포함되는가?'],['상태·버퍼 메모리','프레임 이력과 중간 feature가 실제로 동시에 얼마나 살아 있는가?'],['지속 전력·온도','긴 녹화에서 p95/p99 지연·드롭·클록 변화는 어떤가?'],['정상 복귀','참조 손실·장면 전환·카메라 전환에서 잘못된 이력이 얼마나 빨리 폐기되는가?']])
    cost = '<div class="r-equation">3840 × 2160 × 2 bytes = 16.59 MB / RAW16 frame<br>7 frames = 116.12 MB<br>1 read + 1 write at 30 fps ≈ 0.995 GB/s</div>'
    cost += prose('위 숫자는 4K RAW16 비압축 예시의 산술값이다. 목표 모드나 측정된 Exynos 비용이 아니다. RAW packing·압축·stride·재사용·캐시·feature traffic은 포함하지 않았다. 프레임 저장량과 메모리 전송량을 구분하고, 다중 카메라와 feature 이력이 추가되면 실제 접근 패턴으로 다시 계산해야 한다.')
    cost += note('HW 확장 제안은 “NPU core를 늘리면 된다”가 아니라 목표 영상 이득, 활성 영역, tile/line-buffer 구조, DRAM 왕복, state 크기, 허용 지연을 함께 제시해야 한다.')
    hw = detail.get('hardware', {})
    if hw.get('examples'):
        cost += table(['예시 배열·접근 패턴','계산값','반드시 함께 읽을 가정'], [[x['name'],x['value'],x['assumption']] for x in hw['examples']], '산술 예시 · 실측 성능이나 확정 HW 예산 아님')
    if hw.get('design_comparisons'):
        cost += '<h3>코어 증설 전 비교할 구현 구조</h3>' + prose(hw['design_comparisons'])
    if hw.get('request_after_evidence'):
        cost += '<h3>화질과 비용을 확인한 뒤 제안할 HW 요구</h3>' + prose(hw['request_after_evidence'])
    evaluation = table(['검증 축','필수 대조·지표'], [['화질·충실성','현재 양산 설정, 고전 비학습 복원, 동일 자원 단일 프레임, 동일 입력 다중 프레임을 비교. 글자 획·색 경계·가림 오류와 정상 장면 손상을 별도로 본다.'],['시간 일관성','정지 PSNR 외에 잔상·이중 윤곽·펌핑·상태 오염·장면 전환 회복을 평가. 움직임으로 정렬한 오차에는 가림 마스크가 필요하다.'],['데이터 기여','동일 렌더링/학습 예산에서 합성 추가·보정 추가·선택적 실패 생성의 효과를 분리. 테스트 장면으로 생성기를 튜닝하지 않는다.'],['기술 전이','처음부터 학습한 새 과제와 기존 자산을 재사용한 과제를 같은 자원에서 대조. 공유 용어·아키텍처만으로 재사용 성공을 선언하지 않는다.'],['로봇 전이','보정된 시각·좌표·관측 출처·나이·유효도를 전달. 태그 위치/자세 오차, 라벨 오독·보류, tracking loss·지도 오류로 평가. 미관측 생성 질감은 측정으로 승격하지 않는다.']])
    if detail.get('data_thesis'):
        db = note(detail['data_thesis']) + db
    if detail.get('calibration'):
        calibration += '<h3>측정값으로도 식별할 수 없는 것</h3>' + table(['측정 대상', '측정의 해석 한계'], [[x['item'],x['limit']] for x in detail['calibration']])
    if detail.get('data_experiments'):
        evaluation += '<h3>합성 DB의 기여를 분리하는 실험</h3>' + prose(detail['data_experiments'])
    lt = detail.get('latency', {})
    if lt.get('contract'):
        latency += '<h3>입출력 시각 계약</h3>' + prose(lt['contract'])
    if lt.get('formula'):
        latency += '<div class="r-equation">' + E(lt['formula']) + '</div>'
    if lt.get('cautions'):
        latency += prose(lt['cautions'])
    for key, label in [('stale_map','서로 다른 시각의 맵을 쓸 때'),('feedback','후단 정보를 앞단에 다시 넣을 때')]:
        if lt.get(key):
            latency += '<h3>' + label + '</h3>' + prose(lt[key])
    sections = [('db','학습 DB의 네 계층',db),('calibration','제한된 실측을 어디에 배분할 것인가',calibration),('raw','합성 RAW의 물리적 범위',physical),('latency','7프레임과 신규 지연의 구분',latency),('cost','HW 제안에 필요한 비용 장부',cost),('evaluation','채택을 결정할 평가 계약',evaluation)]
    if detail.get('five_year_logic'):
        sections.append(('horizon','5년 동안 축적할 자산과 병행 연구',prose(detail['five_year_logic'])))
    page(root, 'report-data', '데이터와 실행 조건이 전략의 성립 여부를 결정한다', 'Blender 장면에서 실제 센서 관측, 제품별 정답, 독립 실영상 평가까지 이어지는 개발 계약을 정의합니다.', sections)


def render_evidence(root, papers, editorial):
    cards = ''
    for p in papers:
        summary = get(p, 'takeaway', 'summary', 'problem', 'our_use', 'source_type')
        if not isinstance(summary, str):
            summary = '입력·데이터·실험 장비·결과와 적용 한계를 대조합니다.'
        searchable = json.dumps(p, ensure_ascii=False).lower()
        cards += f'<article class="r-paper" data-paper-search="{E(searchable)}"><div class="r-paper-meta"><span>{E(p.get("venue", "연구"))}</span><span>{E(p.get("year", ""))}</span></div><h3><a href="paper-{paper_id(p)}.html">{E(p["title"])}</a></h3>{prose(summary)}<a class="r-paper-link" href="paper-{paper_id(p)}.html">방법·실험·한계 상세 검증</a></article>'
    controls = f'<div class="r-filter"><label for="paper-query">논문 찾기</label><input id="paper-query" type="search" placeholder="제목 · 학회 · 데이터 · 기술"><span id="paper-count" aria-live="polite">{len(papers)}편</span></div>'
    overview = prose('아래 상세 검증은 논문의 방법·실험 조건과 이 보고서의 제품 제안을 구분한다. “실시간” 수치는 장비·해상도·입력 창·미래 프레임 대기·정밀도를 함께 읽어야 한다. 원문 그림의 이용 조건이 불명확하면 원출처로 연결한다.')
    overview += '<div class="r-grid three">' + card('논문 결과','해당 데이터·장비·비교군에서 저자가 관측한 결과. 타 기종·양산·지속 녹화 성능과 구분한다.') + card('팀 적용 가설','우리 입력·출력·기존 자산으로 이어지는 제안. 실제 소비자·소유권·연산 비용은 별도로 닫아야 한다.') + card('반증 조건','같은 자원 기준선, 정상 장면 손상, 미관측 조건, 다음 단계로의 전이 실패를 함께 정의한다.') + '</div>'
    evidence = controls + '<div class="r-paper-grid">' + cards + '</div><p id="paper-empty" class="r-empty" hidden>검색 조건에 맞는 논문이 없습니다.</p>'
    context = source_list(editorial.get('sources', []))
    scope = note('초록·검색 결과·프로젝트 소개만 확인한 출처는 논문 전체를 세세히 검증한 것으로 집계하지 않는다. 각 상세 페이지의 검증 범위와 원문 위치를 확인할 수 있다. 수치가 없는 것은 확인되지 않은 수치를 채워 넣지 않았기 때문이다.')
    page(root, 'report-evidence', '논문이 입증한 것과 제품이 추가로 입증할 것', '학회 이름이나 논문 수보다, 입력·정답·측정 조건·실패 범위를 확인해 전략의 근거로 사용합니다.', [('reading','근거를 읽는 기준',overview),('papers','논문별 검증 자료',evidence),('industry','산업 자료와 제품 연결',context),('scope','검증 범위와 인용 원칙',scope)])
