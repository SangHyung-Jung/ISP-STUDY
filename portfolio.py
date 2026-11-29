"""A question-led portfolio of proposals, distinct from the technical archive."""
import json
import re
from reports import page, prose, table, note, E, figure
from management import steps, link

ORDER = ['zoom','optics','hdr','flicker','reflection','flare','lighting','multicam','memory','interpolation','aiisp','blender']
GROUPS = [('product','제품 기능 후보','촬영한 영상에서 사용자가 직접 볼 수 있는 변화를 만드는 7개 후보입니다.'),('research','확장 연구','입력이나 활용 범위를 넓히는 3개 연구입니다. 추가 기술과 제품 적용 조건을 따로 확인해야 합니다.'),('foundation','공통 기반·통합 방향','학습 데이터를 만드는 기반과 여러 처리를 함께 개발하는 방향입니다. 독립적인 화질 기능과 구분합니다.')]


def items(root):
    data=json.loads((root/'data/portfolio.json').read_text())
    return sorted(data,key=lambda x:ORDER.index(x['id']))


def destination(t):
    return 'report.html' if t['id']=='zoom' else 'proposal-'+t['id']+'.html'


def paragraphs(values):
    return prose('\n\n'.join(values))


def render_topic(root,t,papers):
    problem=paragraphs(t['problem'])
    problem+=table(['촬영 장면','줄이려는 문제','개발 목표'],[[x['scene'],x['issue'],x['target']] for x in t['scenes']], '문제를 설명하기 위한 예시 · 현재 기기의 결함을 실측해 확정한 목록은 아닙니다.')
    solution=steps([(x['title'],x['body']) for x in t['solution']])
    if t.get('explanation'):
        solution+=paragraphs(t['explanation'])
    team=table(['활용할 수 있는 기존 기술','이번에 새로 확보할 기술'],[[x['existing'],x['new']] for x in t['team']])
    growth=steps([(x['title'],x['body']) for x in t['evolution']], '조건부 발전 경로 · 한 솔루션의 HW 구현에는 통상 2~3년이 걸립니다. 연도별 출시 약속이 아닙니다.')
    growth+=table(['발전 단계','다시 쓰는 자산','추가로 풀 문제','넘어갈 조건'],[[x['title'],x['reuse'],x['new'],x['gate']] for x in t['evolution']])
    data=table(['준비할 것','실제로 할 일','필요한 이유'],[[x['name'],x['action'],x['reason']] for x in t['data']])
    success=prose(t['success'])+note(t['bounds'],True)
    evidence=''
    for src in t['sources']:
        p=papers.get(src.get('id'))
        if p:
            evidence+='<article class="p-evidence"><h3><a href="paper-'+E(p['id'])+'.html">'+E(p['title'])+'</a></h3><p class="r-caption">'+E(str(p.get('venue',''))+' · '+str(p.get('year','')))+'</p>'+prose(src['reason'])+'</article>'
        else:
            evidence+='<article class="p-evidence"><h3><a href="'+E(src['url'])+'" target="_blank" rel="noopener noreferrer">'+E(src['title'])+'</a></h3>'+prose(src['reason'])+'</article>'
    if t['id']=='flicker' and 'flicker' in papers:
        evidence+=figure(papers['flicker'])
        for extra in papers['flicker'].get('additional_figures',[]):
            evidence+=figure({'title':papers['flicker']['title'],'url':papers['flicker']['url'],'figure':extra})
    sections=[('problem','어떤 불편을 해결하려는가',problem),('solution','무엇을 개발하고, 어떻게 동작하는가',solution),('team','왜 우리 팀이 검토할 주제인가',team),('growth','첫 개발 이후 무엇으로 발전시킬 수 있는가',growth),('data','데이터는 어떻게 준비할 것인가',data),('decision','어떤 결과가 있어야 추진할 가치가 있는가',success),('robot','로봇으로 옮길 수 있는 부분은 무엇인가',prose(t['robot'])),('evidence','이 제안을 뒷받침하는 연구와 한계',evidence)]
    page(root,'proposal-'+t['id'],t['title'],t['summary'],sections,metadata='2026.11.29 · '+t['status'])


def render_home(root,topics):
    opening=prose('각 주제를 “어떤 영상이 좋아지는가”부터 설명하는 개발 제안으로 정리했습니다. 상단에서 관심 있는 주제를 선택하면 개발 내용, 우리 팀의 역할, 발전 경로, 데이터 준비와 추진 기준을 같은 순서로 읽을 수 있습니다.')
    opening+='<div class="p-counts"><a href="#product"><strong>7</strong><span>제품 기능 후보</span></a><a href="#research"><strong>3</strong><span>확장 연구</span></a><a href="#foundation"><strong>2</strong><span>공통 기반·통합 방향</span></a></div>'
    opening+=note('12개를 동시에 개발하자는 계획은 아닙니다. 문제와 기술의 관계를 비교하기 위한 주제 구분입니다. 기존 보고의 우선 추천안인 동영상 줌 복원은 유지하되, 다른 후보도 독립적으로 판단할 수 있도록 설명을 확장했습니다.')
    sections=[('guide','관심 있는 문제에서 시작하세요',opening)]
    for kind,title,desc in GROUPS:
        cards='<div class="p-cards">'
        for t in topics:
            if t['kind']!=kind:continue
            cards+='<article class="p-card"><span class="r-label">'+E(t['status'])+'</span><h3><a href="'+destination(t)+'">'+E(t['title'])+'</a></h3>'+prose(t['summary'])+'<a class="m-next" href="'+destination(t)+'">개발 제안 읽기</a></article>'
        sections.append((kind,title,prose(desc)+cards+'</div>'))
    relationships=steps([('영상에서 정보를 모으는 경로','줌 복원에서 시작해, 여러 카메라와 이전에 본 장면의 정보까지 활용 범위를 넓힙니다.'),('카메라 특성을 반영하는 경로','카메라별 흐림 복원에서 시작해, 새 모듈 적응과 영상 처리 공동 학습을 검토합니다.'),('문제별로 분리해 판단할 경로','역광·LED 띠·반사·빛 번짐·조명 조정은 해결 문제와 입력 조건을 각각 확인합니다.')], '주제 간 관계를 설명한 도식 · 자동으로 이어지는 개발 순서가 아닙니다.')
    relationships+=prose('Blender 데이터 기반은 여러 주제에 공통으로 활용할 수 있습니다. 다만 움직임의 정답, 반사 성분의 정답, 렌즈 흐림의 정답은 서로 다르므로 제품별로 무엇을 정답으로 만들지 먼저 정해야 합니다.')
    sections.append(('relations','주제는 나누되, 재사용할 기술은 연결합니다',relationships))
    scope=table(['이전에 논의한 항목','이번 소개 페이지의 위치'],[['SR·광학 복원','줌 복원·카메라별 흐림 복원'],['다중 카메라·3D reconstruction','다중 카메라 복원·장면 기억 복원'],['조명·반사·플레어','인물 조명 조정·유리 반사 제거·빛 번짐 감소'],['시간 처리','LED 밝기 띠 제거와 중간 영상 생성을 분리'],['AI ISP·Blender','영상 처리 공동 학습·가상 촬영 데이터 기반'],['추가로 논의한 HDR','역광 영상 복원']])
    scope+=prose('기존 솔루션의 통상 고도화와 타 팀이 맡은 EIS는 신규 후보에서 제외합니다. 다른 팀과 역할이 겹치는 주제도 그대로 추진하지 않습니다. 실제 입력·출력, 화질 개선 여지, 담당 범위를 확인한 뒤 후보를 선택합니다.')
    sections.append(('scope','이전 논의와의 대응 관계',scope))
    page(root,'index','모바일 영상 화질을 위한 개발 주제','줌·역광·흐림·반사처럼 눈에 보이는 문제에서 출발해, 무엇을 만들고 어떤 기술을 남길지 비교합니다.',sections)


def render_portfolio(root,papers):
    topics=items(root);lookup={p['id']:p for p in papers}
    for t in topics:
        if t['id']!='zoom':render_topic(root,t,lookup)
    render_home(root,topics)
    # All-subject print edition; the shorter zoom PDF remains explicitly scoped.
    parts=[('index','전체 주제 소개'),('report','동영상 줌 화질 복원'),('report-proposal','줌 복원 · 개발 내용'),('report-strategy','줌 복원 · 발전 경로'),('report-data','줌 복원 · 개발 준비')]
    parts += [('proposal-'+t['id'],t['title']) for t in topics if t['id']!='zoom']
    parts += [('report-evidence','연구 근거 색인'),('report-engineering','개발 상세 부록'),('report-review','검토 이력')]
    parts += [('paper-'+p['id'],p['title']) for p in papers]
    sections=[]
    for slug,label in parts:
        html=(root/(slug+'.html')).read_text()
        body=re.search(r'<div class="r-content">(.*)</div><aside class="r-aside">',html,re.S)[1]
        body=re.sub(r'id="([^"]+)"',lambda m:'id="'+slug+'-'+m[1]+'"',body)
        body=re.sub(r'href="#([^"]+)"',lambda m:'href="#'+slug+'-'+m[1]+'"',body)
        body=body.replace('id="report-evidence-paper-query"','id="paper-query"')
        sections.append(('full-'+slug,label,body))
    page(root,'report-full','전체 개발 주제와 연구 근거','주제별 제안과 상세 근거를 모은 인쇄용 자료입니다. 웹에서는 상단의 주제 탭으로 나누어 읽을 수 있습니다.',sections)
