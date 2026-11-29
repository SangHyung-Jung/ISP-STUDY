#!/usr/bin/env python3
"""Build an entirely offline multi-page research atlas from reviewed topic data."""
import json
from pathlib import Path
from html import escape
import re
from visuals import figure

ROOT=Path(__file__).resolve().parent
ORDER=['sr','optics','multicam','reconstruction','lighting','reflection','flare','temporal','aiisp','blender']
raw=[t for name in ('a','b','c') for t in json.loads((ROOT/'data'/f'{name}.json').read_text())]
details={}
for p in sorted((ROOT/'data').glob('detail_*.json')):
    details.update(json.loads(p.read_text()))
for t in raw:
    t.update(details.get(t['id'],{}))
lookup={t['id']:t for t in raw}
topics=[lookup[k] for k in ORDER]
for i,t in enumerate(topics,1):t['number']=f'{i:02d}'
e=lambda v:escape(str(v),quote=True)
def bullets(items,cls=''):
    return f'<ul class="{cls}">'+''.join(f'<li>{e(x)}</li>' for x in items)+'</ul>'
def badge(t):
    c='research' if t['kind']=='핵심 기술' else 'base' if t['kind']=='공통 기반' else ''
    return f'<span class="badge {c}">{e(t["kind"])}</span>'
def link_topic(k,label=None):return f'<a href="{k}.html">{e(label or lookup[k]["title"])}</a>'
def header(active=''):
    links=[('report','전략 보고서'),('library','이전 연구 자료'),('paths','발전 경로'),('compare','나란히 비교'),('sources','연구 근거')]
    return '<a class="skip" href="#main">본문으로 이동</a><header class="topbar"><a class="brand" href="library.html"><span class="brand-icon" aria-hidden="true">◈</span> ISP Research Atlas</a><nav aria-label="주요 메뉴">'+''.join(f'<a href="{k}.html" '+('aria-current="page"' if k==active else '')+f'>{v}</a>' for k,v in links)+'<button class="search-trigger" data-search-open aria-label="전체 자료 검색">검색 <kbd>⌘ K</kbd></button></nav></header>'
def layout(title,body,active='',topic=''):
    document=bool(topic) or title.startswith('Path ')
    body='<div class="legacy-review-note">이 페이지는 기존 탐색 주제의 상세 자료입니다. 최신 조건과 우선순위는 <a href="report.html">2026.11.29 전략 재검토 보고서</a>에서 확인하세요.</div>'+body
    content=('<article class="reading-main">'+body+'</article><aside class="reading-rail"><nav id="page-outline" aria-label="이 글의 목차"></nav></aside>') if document else body
    mainclass='shell document-layout' if document else 'shell'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{e(title)} · ISP Research Atlas</title><meta name="description" content="Exynos Visual Solution 신규 기술 검토: 문제 장면, 동작 원리, Blender DB, 후속 기술 및 연구 근거."><link rel="stylesheet" href="assets/style.css"><link rel="stylesheet" href="assets/editorial.css"><link rel="stylesheet" href="assets/report.css"><link rel="icon" href="assets/icon.svg" type="image/svg+xml"><script defer src="assets/data.js"></script><script defer src="assets/app.js"></script><script defer src="assets/editorial.js"></script><noscript><style>.panel[hidden]{{display:block!important}}.tabbar,.controlbar,.reading-controls,.reading-rail,[data-search-open],[data-copy-link],[data-print]{{display:none}}canvas{{display:none}}</style></noscript></head><body data-topic="{topic}" data-page="{e(active)}">{header(active)}<main id="main" tabindex="-1" class="{mainclass}">{content}</main><footer class="site-footer">ISP Research Atlas · 공개 연구를 바탕으로 작성한 기술 검토 노트 · 2026.11.29<br>그림은 설명용 도식입니다. 연구 결과와 개발 제안을 구분해 읽어 주세요.<a href="sources.html">출처와 해석 범위</a></footer></body></html>'''
def write(name,body,title,active='',topic=''):(ROOT/f'{name}.html').write_text(layout(title,body,active,topic))
DEEP_PAPER_IDS={'sr':['superf','refvsr','raw26'],'optics':['optics','defocus'],'multicam':['refvsr','zoomgs'],'reconstruction':['instant-ngp','splatsure','gs-slam','mobiler2l'],'lighting':[],'reflection':['reflection'],'flare':[],'temporal':['flicker','hdrflow'],'aiisp':['paramisp','rawformer','uniisp','raw26'],'blender':['graphics2raw','real-hdrv','defocus']}
def deep_sources(ident):
    paper_path=ROOT/'data'/'report_papers.json'
    papers=json.loads(paper_path.read_text()) if paper_path.exists() else []
    lookup={p['id']:p for p in papers}
    links=''.join('<li><a href="paper-'+k+'.html">'+e(lookup[k]['title'])+'</a></li>' for k in DEEP_PAPER_IDS.get(ident,[]) if k in lookup)
    if not links:return ''
    return '<div class="note subsection"><h3>원문 상세 검증 · 2026.11.29 재검토</h3><p>학습·평가 데이터, 입력 시각, 실험 장비와 한계를 추가 대조했습니다. 아래 관련 논문은 서로 같은 문제를 푼다는 뜻이 아니며 적용 경계도 함께 읽어 주세요.</p><ul>'+links+'</ul><p><a href="report-evidence.html">전체 논문 검증표</a></p></div>'
def source(s):return f'''<article class="source-card"><div class="source-meta"><span>{e(s['year'])}</span><span>{e(s['status'])}</span></div><h3><a href="{e(s['url'])}" target="_blank" rel="noopener noreferrer">{e(s['title'])}</a></h3><div class="source-findings"><p><b>연구에서 확인되는 것</b>{e(s['finding'])}</p><p><b>이 자료만으로 주장할 수 없는 것</b>{e(s['limit'])}</p></div></article>'''
def prose(value):
    parts=re.split(r'(?<=[.!?])\s+',str(value))
    chunks=[' '.join(parts[i:i+2]) for i in range(0,len(parts),2)] if len(str(value))>170 else [str(value)]
    return ''.join('<p>'+e(x)+'</p>' for x in chunks if x)
def labeled(fields):
    return '<dl class="detail-fields">'+''.join(f'<div><dt>{e(label)}</dt><dd>{prose(value)}</dd></div>' for label,value in fields)+'</dl>'
def detail_controls(group):
    return f'<div class="reading-controls"><button class="button small" data-expand="{group}">상세 모두 펼치기</button><button class="button small" data-collapse="{group}">상세 모두 접기</button></div>'
def problem_detail(t):
    d=t.get('problem_detail')
    if not d:return ''
    cause=''.join(f'<article class="cause-step"><span class="step-label">원인 {i+1}</span><h3>{e(x["title"])}</h3><p>{e(x["body"])}</p></article>' for i,x in enumerate(d['causal_chain']))
    cases=''
    for i,c in enumerate(d['cases']):
        cases+=f'<details class="deep-detail case-detail" data-detail-group="cases" '+('open' if i==0 else '')+f'><summary><span class="detail-kicker">장면 {i+1:02d}</span><span>{e(c["title"])}</span></summary><div class="detail-body">'+labeled([('촬영 조건',c['setup']),('시간에 따라 벌어지는 일',c['sequence']),('영상에서 보이는 증상',c['symptoms']),('왜 이런 현상이 생기는가',c['cause']),('기존 처리로 부족한 이유',c['baseline_limit'])])+'</div></details>'
    return f'''<section class="deep-section"><div class="eyebrow">문제 살펴보기</div><h2>어떤 조건에서, 왜 문제가 생기는가</h2><p class="reading-lead">{e(d['overview'])}</p><div class="cause-chain">{cause}</div><div class="sectionbar subsection"><h3>서로 다른 실패 장면 3가지</h3>{detail_controls('cases')}</div>{cases}<div class="note subsection"><h3>이 주제에서 해결할 범위</h3><p>{e(d['boundary'])}</p></div><div class="reading-next"><a class="button primary" href="#mechanism">구체적인 해결 설계 읽기</a><a class="button" href="#evidence">연구 근거 확인</a></div></section>'''
def solution_detail(t):
    d=t.get('solution_detail')
    if not d:return ''
    stages=''
    for i,s in enumerate(d['stages']):
        stages+=f'<details class="deep-detail solution-step" data-detail-group="solution" {"open" if i==0 else ""}><summary><span class="detail-kicker">처리 {i+1:02d}</span><span>{e(s["title"])}</span></summary><div class="detail-body">'+labeled([('사용할 입력',s['input']),('어떻게 처리하는가',s['operation']),('어떤 결과가 남는가',s['output']),('이 단계가 필요한 이유',s['why'])])+'</div></details>'
    walkthrough=''.join(f'<article class="walk-moment"><div class="step-label">{e(x["moment"])}</div>'+labeled([('관측',x['observation']),('판단',x['decision']),('출력·상태',x['result'])])+'</article>' for x in d['walkthrough'])
    fallback=''.join('<article class="fallback-card">'+labeled([('실패 징후',x['trigger']),('처리 대응',x['response']),('감수하는 손실',x['tradeoff'])])+'</article>' for x in d['fallbacks'])
    checks=''.join('<article class="verification-card">'+labeled([('검증 장면·항목',x['test']),('비교 대상',x['compare']),('통과 판단의 방향',x['pass_condition'])])+'</article>' for x in d['verification'])
    tr=d['training']
    return f'''<section class="deep-section"><div class="eyebrow">해결 설계 · 검토 제안</div><h2>입력에서 출력까지, 실제 처리 과정</h2><p class="reading-lead">{e(d['objective'])}</p><div class="note representation"><h3>내부에서 표현해야 할 정보</h3><p>{e(d['representation'])}</p></div><p class="small muted subsection">아래 단계는 기존 공개 연구를 참고한 설계안입니다. 특정 논문의 구현을 그대로 재현한 것이 아니며, 실제 Exynos 데이터 경로·비용·화질 검증이 필요합니다.</p><div class="sectionbar subsection"><h3>단계별 입력과 처리 방법</h3>{detail_controls('solution')}</div>{stages}<section class="subsection"><h3>한 장면을 끝까지 따라가 보면</h3><p class="muted small">시간·순서 표기는 설명을 위한 가상 사례이며 측정한 지연이나 FPS가 아닙니다.</p><div class="walkthrough">{walkthrough}</div></section><section class="subsection"><h3>이 동작을 학습시키는 방법</h3><div class="box">{labeled([('학습 pair와 정답',tr['pairs']),('학습에서 줄여야 할 오류',tr['objectives']),('실제 영상으로 보정할 부분',tr['real_adaptation'])])}</div></section><section class="subsection"><h3>잘못 복원할 위험이 있을 때의 대응</h3><div class="fallback-grid">{fallback}</div></section><section class="subsection"><h3>해결됐다고 판단하려면 무엇을 비교하는가</h3><p class="small muted">정량 임계값은 목표 모드와 실제 baseline을 측정한 뒤 정의합니다. 아래는 검증 설계이며 이미 달성한 성능이 아닙니다.</p><div class="verification-grid">{checks}</div></section><div class="note warn subsection"><h3>Exynos 경로에 연결할 때 확인할 부분</h3><p>{e(d['integration'])}</p></div><div class="reading-next"><a class="button" href="#data">DB·Blender 설계</a><a class="button" href="#evidence">연구 근거와 한계</a></div></section>'''
def context():return '''<details class="context-note"><summary>이 자료가 유지하는 개발 전제</summary><div class="context-grid"><p><b>현재 자산</b><br>segmentation·OF/ME·depth·OD 및 일부 3AA. 기존 솔루션의 통상 고도화는 신규 과제에서 제외. DVNR은 우리 팀 소관으로 차별화된 후속 픽셀 복원은 검토 가능. EIS는 타 팀 소관으로 제외.</p><p><b>HW와 입력</b><br>VPS = NPE + CASIP, 1 core. 별도 NPU는 4 cores 사용 가능. 현재 서비스는 BYRP 후 축소 영상을 사용하지만 신규 입력 제약은 아님. RAW·중간·최종 출력 연결 가능. 기존 RAW→최종 지연 약 7프레임과 신규 증분 지연은 구분.</p><p><b>제품 범위</b><br>기존 3AA 소비 로직 변경을 전제하지 않음. 새 픽셀 출력 솔루션은 가능하나 해당 입력·출력 경로는 별도 정의 필요.</p><p><b>개발 조건</b><br>실측 RAW는 제한적. Blender 자산 활용. 솔루션 한 개에 HW 구현 포함 통상 2~3년. 모바일 영상 화질이 우선이며 차량은 제외.</p></div></details>'''

cards=''
for t in topics:
    category='base' if t['kind']=='공통 기반' else 'research' if t['kind']=='핵심 기술' else 'product'
    cards+=f'''<article class="topic-card" data-kind="{category}"><a href="{t['id']}.html" tabindex="-1" aria-hidden="true"><canvas class="card-visual" data-scene="{t['id']}" aria-hidden="true"></canvas></a><div class="card-content"><div class="card-top"><span class="topic-no mono">TOPIC {t['number']}</span>{badge(t)}</div><h3>{link_topic(t['id'])}</h3><p>{e(t['subtitle'])}</p><div class="card-links"><a href="{t['id']}.html">주제 살펴보기</a><a class="new-window" href="{t['id']}.html" target="_blank" rel="noopener">새 창으로 열기</a></div></div></article>'''
home='''<div class="report-link-banner"><a href="report.html">전략 재검토 보고서 · 핵심 판단부터 읽기</a><p>최신 보고서는 동영상 줌 화질 복원을 우선 추천합니다. 아래는 이전에 조사한 연구 주제의 보관 자료이며 현재 개발 우선순위가 아닙니다.</p></div><section class="hero"><div><div class="eyebrow">모바일 영상 · AI ISP 연구 노트</div><h1>무엇을 복원하고,<br>어디로 확장할 것인가.</h1><p>문제 장면에서 시작해 입력·출력, 학습 데이터,<br>다음 기술까지 연결하는 주제별 연구 자료.</p><div class="countline"><span><strong>10</strong>검토 주제</span><span><strong>3</strong>연결 경로</span></div><p class="hero-note"><b>주제는 10개입니다.</b> 3개 경로는 주제 사이의 관계를 설명합니다. 10개를 모두 개발하자는 뜻이 아닙니다.</p></div><div class="hero-map"><div class="map-label mono">문제에서 다음 기술까지</div><div class="map-base">Blender · 실측 보정 · 실제 영상 평가</div><div class="map-tracks"><a href="path-a.html" target="_blank" rel="noopener">관측을 모아 복원<small>SR · 다중 카메라<br>장면 Reconstruction</small></a><a href="path-b.html" target="_blank" rel="noopener">카메라 열화 복원<small>광학 · 센서 조건<br>적응형 AI ISP</small></a><a href="path-c.html" target="_blank" rel="noopener">장면 성분 분해<small>조명 · 반사<br>제어 가능한 영상</small></a></div><div class="map-bottom">첫 모바일 제품 → 축적할 기술 → 다음 해결 문제</div></div></section><div class="index-note">모든 주제는 독립 페이지로 열립니다. 각 페이지의 5개 탭에서 문제 장면, 동작 원리, DB·Blender, 발전 경로, 연구 근거를 확인하세요. 08번은 서로 다른 두 시간 문제를 하위 항목으로 구분합니다.</div><section aria-label="주제 목록"><div class="sectionbar"><h2>검토 주제 <span id="results-count" class="small muted">10개 주제</span></h2><div class="tools"><label class="sr-only" for="topic-search">주제 검색</label><input class="search" type="search" id="topic-search" placeholder="주제·문제 검색" aria-label="주제 검색"><button class="filter active" data-filter="all" aria-pressed="true">전체</button><button class="filter" data-filter="product" aria-pressed="false">제품 후보</button><button class="filter" data-filter="research" aria-pressed="false">핵심 기술</button><button class="filter" data-filter="base" aria-pressed="false">공통 기반</button></div></div><div class="topic-grid">'''+cards+'''</div><p class="empty" id="empty-results" hidden>조건에 맞는 주제가 없습니다. 검색어 또는 분류를 바꿔 주세요.</p></section>'''+context()
write('index',home,'10개 검토 주제','index')

for i,t in enumerate(topics):
    ident=t['id'];sc=t['scenario']
    branches=''
    branchcontrols=''
    if t.get('branches'):
        branches='<div class="branches two-col">'+''.join(f'<article class="branch"><h3>{e(b["title"])}</h3><p><b>문제</b> {e(b["problem"])}</p><p><b>출력</b> {e(b["output"])}</p><p><b>Blender</b> {e(b["blender"])}</p><p><b>한계</b> {e(b["limit"])}</p></article>' for b in t['branches'])+'</div>'
        branchcontrols='<div class="controlbar" role="group" aria-label="시간 문제 하위 예시"><button class="filter active" data-temporal="flicker" aria-pressed="true">8-A 조명 flicker</button><button class="filter" data-temporal="interpolation" aria-pressed="false">8-B 중간 시각 복원</button><span class="small muted" id="temporal-note">광원 변조와 센서 읽기의 관계</span></div>'
    body=f'''<div class="breadcrumb"><a href="library.html">주제 목차</a> / TOPIC {t['number']} / {e(t['kind'])}</div><section class="topic-heading"><div><div class="eyebrow">TOPIC {t['number']} · {e(t['kind'])}</div><h1>{e(t['title'])}</h1><p class="lead">{e(t['subtitle'])}</p></div><div class="heading-actions"><a class="button" href="compare.html?a={ident}&b={'optics' if ident=='sr' else 'sr'}">다른 주제와 비교</a><a class="button" href="{ident}.html" target="_blank" rel="noopener">새 창</a><button class="button" data-copy-link>링크 복사</button><button class="button" data-print>인쇄</button></div></section><div class="tabbar" role="tablist" aria-label="주제 설명">'''
    tabs=[('problem','문제 장면'),('mechanism','동작 원리'),('data','DB · Blender'),('evolution','발전 경로'),('evidence','연구 근거')]
    for key,label in tabs:body+=f'<button role="tab" id="tab-{key}" data-tab="{key}" aria-controls="{key}" aria-selected="{str(key=="problem").lower()}" tabindex="{0 if key=="problem" else -1}">{label}</button>'
    body+='</div>'
    body+=f'''<section class="panel" id="problem" role="tabpanel" aria-labelledby="tab-problem"><div class="scenario-text"><p class="question">{e(t['question'])}</p><p>{e(sc['setting'])}</p></div><div class="problem-layout"><div class="scene-box"><div class="scene-header"><h2>{e(sc['title'])}</h2><span class="concept">설명용 개념도 · 실제 모델 출력 아님</span></div>{branchcontrols}<div class="scene-pair"><div class="scene-half"><div class="caption" id="before-label">문제 입력</div><canvas class="scene-canvas" data-after="false" role="img" aria-label="{e(sc['problem'])}">문제 입력 개념도: {e(sc['problem'])}</canvas></div><div class="scene-half after"><div class="caption" id="after-label">목표 출력 개념</div><canvas class="scene-canvas" data-after="true" role="img" aria-label="{e(sc['desired'])}">목표 출력 개념도: {e(sc['desired'])}</canvas></div></div><div class="controlbar"><label for="severity" id="condition-name">입력 조건</label><input type="range" id="severity" min="0" max="100" value="60"><output id="severity-value" for="severity">중간 조건 · 개념</output><button class="preset" data-preset="20">약한 조건</button><button class="preset" data-preset="90">강한 조건</button><button class="button small" id="play-scene" aria-pressed="false">움직임 보기</button></div><p class="scene-description">조절값은 현상을 설명하기 위한 그래픽 변수입니다. 물리 단위·논문 측정값·복원 성능을 나타내지 않습니다. 오른쪽은 목표 표현이며 입력으로부터 실행한 복원 결과가 아닙니다.</p></div><aside class="side-stack"><div class="note"><h3>사용자가 겪는 문제</h3><p>{e(sc['problem'])}</p></div><div class="note"><h3>솔루션의 목표</h3><p>{e(sc['desired'])}</p></div></aside></div><div class="note warn subsection"><h3>이 장면에서의 한계</h3><p>{e(sc['limit'])}</p></div>{branches}<p class="small muted subsection">관련 연구와 적용 범위는 <a href="#evidence" data-go-tab="evidence">연구 근거 탭</a>에 연결했습니다. 장면 설정과 제품 목표는 본 검토의 예시·제안입니다.</p></section>'''
    body=body.removesuffix('</section>')+problem_detail(t)+'</section>'
    flow=''.join(f'<article class="flow-step"><div class="step-label mono">처리 단계 {j+1:02d}</div><h3>{e(z["title"])}</h3><p>{e(z["body"])}</p></article>' for j,z in enumerate(t['steps']))
    body+=f'''<section class="panel" id="mechanism" role="tabpanel" aria-labelledby="tab-mechanism" hidden><div class="takeaway"><span class="takeaway-label">핵심 아이디어</span>{prose(t['summary'])}</div>{figure(ident)}<div class="two-col"><div class="box"><h2>무엇을 받는가</h2>{bullets(t['inputs'])}</div><div class="box"><h2>무엇을 내보내는가</h2>{bullets(t['outputs'])}</div></div><div class="flow">{flow}</div><div class="box"><h2>새로 확보할 기술</h2><p class="muted">기존 segmentation·OF·depth의 통상 고도화와 구분되는 연구 범위입니다.</p>{bullets(t['novelty'],'checklist')}</div><div class="note warn subsection"><h3>제품 구조를 읽는 기준</h3><p>이 흐름은 개발 제안입니다. 기존 3AA 소비 인터페이스 변경을 전제하지 않습니다. 직접 픽셀을 출력하는 솔루션은 입력 해상도·버퍼·출력 지점을 별도로 정의해야 하며, 별도 NPU 사용 가능 여부가 처리량을 보장하지는 않습니다.</p></div></section>'''
    body=body.removesuffix('</section>')+solution_detail(t)+'</section>'
    stages=''.join(f'<article class="data-stage"><div class="step-label mono">데이터 자산 {j+1:02d}</div><h3>{e(z["title"])}</h3><p>{e(z["body"])}</p></article>' for j,z in enumerate(t['blender']))
    body+=f'''<section class="panel" id="data" role="tabpanel" aria-labelledby="tab-data" hidden><h2>Blender로 무엇을 만들어야 하는가</h2><p class="panel-intro">최종 RGB pair뿐 아니라 장면 상태·관측 조건·정답의 출처를 함께 보존합니다.</p><div class="three-col">{stages}</div><div class="two-col subsection"><article class="box"><h3>소량 실측이 필요한 부분</h3>{bullets(t['realdata'],'checklist')}</article><article class="box"><h3>실제 효과를 확인하는 평가</h3>{bullets(t['validation'],'checklist')}</article></div><div class="note warn subsection"><h3>GT의 종류를 혼동하지 않기</h3><p>합성 GT는 시뮬레이터 내부의 정답입니다. 실제 영상의 reconstruction 결과는 pseudo-GT입니다. 실제 폰의 독립 평가 장면은 학습·calibration·조건 탐색에 재사용하지 않습니다. Cycles sampling noise와 센서 shot/read noise도 별개입니다.</p></div></section>'''
    evos=''.join(f'<article class="evo-card"><div class="step-label mono">확장 단계 {j+1:02d}</div><h3>{e(z["title"])}</h3><dl><dt>축적하는 자산</dt><dd>{e(z["asset"])}</dd><dt>다음으로 해결하는 문제</dt><dd>{e(z["benefit"])}</dd><dt>새로 필요한 연구·조건</dt><dd>{e(z["requires"])}</dd></dl></article>' for j,z in enumerate(t['evolution']))
    robot=t['robot']
    related=''.join(f'<a class="button" href="{k}.html">{e(lookup[k]["title"])}</a>' for k in t['related'] if k in lookup)
    body+=f'''<section class="panel" id="evolution" role="tabpanel" aria-labelledby="tab-evolution" hidden><h2>이 기술을 확보한 뒤 어디로 가는가</h2><p class="panel-intro">아래 화살표는 연구 자산의 재사용 관계입니다. 매년 한 단계 완료가 아니며, 제품 하나의 HW 구현까지 통상 2~3년이 걸리는 중첩 개발을 전제로 합니다.</p><div class="evolution">{evos}</div><div class="robot-band"><div><div class="eyebrow" style="color:#7ce0d5">로봇으로 확장</div><h3>로봇에 이전할 기술</h3><p>{e(robot['transfer'])}</p></div><div><h3>구체적인 사용 장면</h3><p>{e(robot['example'])}</p></div><div><h3>추가로 검증할 것</h3><p>{e(robot['gap'])}</p></div></div><div class="related"><a class="button primary" href="paths.html">전체 발전 경로 보기</a>{related}</div></section>'''
    body+=f'''<section class="panel" id="evidence" role="tabpanel" aria-labelledby="tab-evidence" hidden><h2>연구가 보여준 것과 아직 검증할 것</h2><p class="panel-intro">문제·방법의 근거는 공개 논문과 공식 자료입니다. 이 페이지의 제품 구성·발전 경로·로봇 확장은 별도 검증이 필요한 제안입니다. 원문은 새 창으로 열립니다.</p>{deep_sources(ident)}{''.join(source(s) for s in t['sources'])}<div class="box subsection"><h3>채택 전 핵심 검토 항목</h3>{bullets(t['risks'],'checklist')}</div></section>'''
    prev=topics[i-1] if i else None;nxt=topics[i+1] if i+1<len(topics) else None
    body+='<nav class="next-nav" aria-label="이전 다음 주제">'+(f'<a href="{prev["id"]}.html">이전 · {e(prev["title"])}</a>' if prev else '<a href="library.html">전체 목차</a>')+(f'<a href="{nxt["id"]}.html">다음 · {e(nxt["title"])}</a>' if nxt else '<a href="paths.html">발전 경로</a>')+'</nav>'
    write(ident,body,t['title'],topic=ident)

routes=[('a','관측을 모아 복원','SR에서 장면 관측 통합으로',[
('영상 SR','sr','여러 프레임의 유효 디테일·가림 신뢰도·시간 상태를 확보한다.','줌 디테일의 불안정과 반복 무늬 손실'),
('다중 카메라·기하 융합','multicam','다른 위치의 관측을 연결하려면 calibration·가시성·센서 차이 처리라는 새 연구가 필요하다.','공통 영역의 정보 활용과 전환 불연속'),
('장면 Reconstruction','reconstruction','표면에 연결한 관측을 갱신·폐기한다. pose·동적 변화·메모리 비용을 추가 검증한다.','긴 시점 변화와 가림 이후의 정보 재사용')], '다중 카메라는 필수 순서가 아닙니다. 단일 카메라의 기하 기반 복원으로도 확장할 수 있습니다. NGP는 특정 표현 선택지이며 별도 제품 단계가 아닙니다.'),
('b','카메라 열화를 복원','광학 복원에서 조건부 AI ISP로',[
('광학 복원','optics','특정 모듈의 PSF와 실제 복원 한계를 측정한다.','주변부 흐림·색수차·제한적 defocus'),
('실측 보정 가상 카메라','blender','장면과 카메라 모델을 분리하고 다른 모듈의 조건을 재현한다. 센서·광학 calibration이 추가된다.','합성/실제 입력 분포 차이'),
('센서 적응형 AI ISP','aiisp','공통 모델과 모듈별 조건을 분리한다. 새 센서의 실제 영상 평가가 필요하다.','센서·촬영 모드 변경 시 복원 품질 편차')], '광학·센서 HW 변경은 첫 제품의 필수 조건이 아닙니다. 공동 광학 설계는 협업 이후의 선택지이며, 전체 ISP를 하나의 네트워크로 합치는 것도 필수가 아닙니다.'),
('c','장면 성분을 분해','제한된 조명 제어에서 해석 가능한 영상으로',[
('영상 조명 보정','lighting','질감과 조명을 구분하고 제한된 soft lighting을 안정적으로 출력한다.','강한 그림자와 번들거림'),
('성분별 영상 표현','lighting','고유 색·음영·specular를 분리한다. 재질 다양성과 분해 모호성을 추가 연구한다.','수정할 성분을 선택하기 어려운 문제'),
('다층 장면 해석','reflection','반사·투과를 다루려면 별도의 레이어 DB·움직임·가시성 모델이 필요하다.','유리의 중첩상과 관측 해석')], '조명 보정이 반사 제거로 자동 확장되지는 않습니다. 두 제품은 성분 분해라는 기반을 공유할 수 있지만 각기 다른 정답과 물리 모델이 필요합니다.')]
from paths_content import render_paths
paths=render_paths(ROOT,routes,link_topic,context)
write('paths',paths,'주제 사이의 발전 경로','paths')
for k,title,*_ in routes:
    write('path-'+k,render_paths(ROOT,routes,link_topic,context,selected=k),'Path '+k.upper()+' · '+title,'paths')
options=lambda selected:''.join(f'<option value="{t["id"]}" '+('selected' if t['id']==selected else '')+f'>{t["number"]}. {e(t["title"])}</option>' for t in topics)
compare='''<div class="eyebrow">같은 기준으로 비교하기</div><h1>두 주제를 같은 기준으로.</h1><p class="panel-intro">주제의 우열을 점수로 단정하지 않고, 해결 문제와 필요한 자산을 비교합니다. 각 상세 페이지를 새 창으로 열어 함께 검토할 수 있습니다.</p><div class="compare-selects"><div class="select-wrap"><label for="compare-a">왼쪽 주제</label><select id="compare-a">'''+options('sr')+'''</select></div><div class="select-wrap"><label for="compare-b">오른쪽 주제</label><select id="compare-b">'''+options('optics')+'''</select></div></div><p id="compare-same" class="index-note" hidden>같은 주제를 선택했습니다. 서로 다른 주제를 선택하면 차이를 비교할 수 있습니다.</p><div class="scene-box"><div class="scene-pair"><div class="scene-half"><div class="caption" id="compare-title-a">영상 SR</div><canvas class="scene-canvas" id="compare-canvas-a" role="img" aria-label="왼쪽 주제 문제 장면 개념도"></canvas></div><div class="scene-half"><div class="caption" id="compare-title-b">광학 복원</div><canvas class="scene-canvas" id="compare-canvas-b" role="img" aria-label="오른쪽 주제 문제 장면 개념도"></canvas></div></div><p class="scene-description">설명용 개념도입니다. 실제 성능 비교 이미지가 아닙니다.</p></div><table class="compare-table subsection"><caption class="small muted" style="text-align:left;padding-bottom:10px">선택한 두 주제의 문제·데이터·발전 방향 비교</caption><tbody id="comparison-body"></tbody></table><div class="compare-links"><a class="button primary" id="compare-link-a" href="sr.html" target="_blank" rel="noopener">왼쪽 상세 새 창</a><a class="button primary" id="compare-link-b" href="optics.html" target="_blank" rel="noopener">오른쪽 상세 새 창</a></div><noscript><p>비교 기능에는 JavaScript가 필요합니다. <a href="library.html">각 주제 페이지</a>는 JavaScript 없이도 본문을 읽을 수 있습니다.</p></noscript>'''
write('compare',compare,'주제 비교','compare')
sources='''<div class="eyebrow">공개 연구와 해석 범위</div><h1>연구 근거와 해석 범위.</h1><p class="panel-intro">주제별 3개씩, 총 30개 출처 항목을 수록했습니다. 일부 논문은 여러 주제에서 인용됩니다. 논문의 효과와 제안된 Exynos 제품 구조·로봇 확장을 구분해 읽어 주세요. 자료 정리 2026.11.28 · 상세 설명 및 발전 경로 보강 2026.11.29. 연결별 추가 근거는 <a href="paths.html">발전 경로 페이지</a>에 별도로 수록했습니다.</p><div class="three-col"><div class="note"><h3>공개 근거</h3><p>원문·저자 프로젝트·공식 문서가 보여준 방법과 결과입니다.</p></div><div class="note"><h3>개발 제안</h3><p>모바일 제품 범위, 후속 기술의 연결, 로봇 활용은 본 검토의 제안입니다.</p></div><div class="note warn"><h3>개념 예시</h3><p>전후 그림과 조절값은 설명용입니다. 실제 모델 출력·측정 성능을 대신하지 않습니다.</p></div></div><nav class="mini-nav subsection" aria-label="출처 주제 바로가기">'''+''.join(f'<a href="#source-{t["id"]}">{t["number"]} {e(t["title"])}</a>' for t in topics)+'</nav>'
sources='<div class="report-link-banner"><a href="report-evidence.html">논문별 원문 상세 검증 읽기</a><p>아래는 기존 출처 색인입니다. 재검토 보고서는 논문별 입력·데이터·HW·수치·한계를 독립 페이지로 제공합니다.</p></div>'+sources
for t in topics:sources+=f'<section class="all-source-group" id="source-{t["id"]}"><h2>{t["number"]}. {link_topic(t["id"])}</h2>'+''.join(source(s) for s in t['sources'])+'</section>'
write('sources',sources,'연구 근거 모음','sources')
(ROOT/'assets'/'data.js').write_text('window.ATLAS = '+json.dumps([{k:v for k,v in t.items() if k not in ('problem_detail','solution_detail')} for t in topics],ensure_ascii=False).replace('</','<\\/')+';\n')
(ROOT/'assets'/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#102a3b"/><path d="M32 12 52 32 32 52 12 32Z" fill="none" stroke="#6ae1da" stroke-width="4"/><circle cx="32" cy="32" r="7" fill="#6ae1da"/></svg>')
from reports import render_reports
render_reports(ROOT)
print(f'Built {len(list(ROOT.glob("*.html")))} HTML pages; {len(topics)} topics; {sum(len(t["sources"]) for t in topics)} evidence entries.')
