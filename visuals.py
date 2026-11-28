"""Original inline vector explanations. All scenes are conceptual, never measured results."""
from html import escape as esc

INK='#20283d';ACC='#6055d9';TEAL='#087f8c';MUTED='#617086'
def txt(x,y,s,size=15,color=INK,anchor='start'):
 return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{esc(s)}</text>'
def box(x,y,w,h,label='',fill='#fff',stroke='#d6dce6'):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}"/>'+ (txt(x+w/2,y+h/2+5,label,15,INK,'middle') if label else '')
def line(x,y,x2,y2,color=ACC,dash=False):
 return f'<path d="M{x} {y} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="2"'+(' stroke-dasharray="5 5"' if dash else '')+'/>'
def arrow(x,y,x2,y2):return line(x,y,x2,y2)+f'<path d="M{x2-7} {y2-4} L{x2} {y2} L{x2-7} {y2+4}" fill="none" stroke="{ACC}" stroke-width="2"/>'
def grid(x,y,n=5,step=16):
 return ''.join(f'<rect x="{x+i*step}" y="{y+j*step}" width="{step-2}" height="{step-2}" rx="2" fill="{ACC if (i+j)%3==0 else "#dedbf6"}"/>' for i in range(n) for j in range(n))
def surface(x,y,color=TEAL):
 return ''.join(f'<circle cx="{x+i*19+j*5}" cy="{y+j*16-i*3}" r="3.8" fill="{color}" opacity="{.4+(i+j)%3*.25}"/>' for i in range(7) for j in range(5))
def photo(x,y,label):
 return box(x,y,130,93,fill='#edf2f7')+f'<path d="M{x+10} {y+75} L{x+47} {y+32} L{x+75} {y+60} L{x+94} {y+43} L{x+120} {y+75} Z" fill="#c1c6e5"/><circle cx="{x+101}" cy="{y+23}" r="9" fill="#eab65d"/>'+txt(x+65,y+115,label,14,MUTED,'middle')
def figure(kind):
 p='';title='';caption=''
 if kind=='sr':
  title='서로 다른 프레임에서 실제 디테일을 모으기'
  for i in range(3):p+=box(30+i*32,40+i*27,114,100,fill='#f3f1fc')+grid(43+i*32,52+i*27,5,17)
  p+=arrow(230,120,294,120)+box(310,65,165,110,'정렬 · 가림 제외',fill='#efedf9')+arrow(491,120,548,120)+grid(573,62,8,15)+txt(115,244,'조금씩 다른 샘플',15,MUTED,'middle')+txt(392,210,'유효한 관측만 결합',15,MUTED,'middle')+txt(632,210,'더 촘촘한 출력 격자',15,MUTED,'middle')
  caption='프레임을 많이 쓰는 것보다 같은 표면을 올바르게 맞추는 것이 중요합니다. 모든 입력에서 사라진 정보는 정확히 복원할 수 없습니다.'
 elif kind=='optics':
  title='화면 위치에 따라 달라지는 광학 열화'
  p+=photo(32,72,'입력 영상')
  for x,y,r in [(230,100,5),(280,100,12),(330,100,20)]:p+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ACC}" opacity=".28"/><circle cx="{x}" cy="{y}" r="3" fill="{ACC}"/>'
  p+=txt(280,160,'위치 · 거리별 PSF',15,MUTED,'middle')+arrow(365,120,423,120)+box(438,65,140,110,'조건부 복원',fill='#efedf9')+arrow(590,120,621,120)+grid(640,83,4,16)+txt(674,210,'경계 보존',15,MUTED,'middle')
  caption='PSF는 한 점의 빛이 영상에서 얼마나 퍼지는지를 나타냅니다. 주변부·초점·깊이에 맞는 조건으로 복원 강도를 조절합니다.'
 elif kind=='multicam':
  title='다른 카메라가 본 디테일, 같은 표면일 때만 사용'
  p+=box(36,54,102,58,'메인')+box(36,180,102,58,'망원')
  p+=f'<path d="M138 83 L390 35 L390 255 Z" fill="#6055d911" stroke="{ACC}"/><path d="M138 209 L390 95 L390 200 Z" fill="#087f8c18" stroke="{TEAL}"/>'
  p+=box(310,100,32,100,fill='#e5ac6d')+txt(327,226,'가림',14,MUTED,'middle')+line(390,35,390,255,TEAL)+arrow(424,143,482,143)+photo(515,74,'기준 시점의 출력')+txt(264,280,'겹치는 시야 + 동일 표면 + 선명한 관측',15,INK,'middle')
  caption='시야가 겹쳐도 두 카메라에서 같은 표면이 보인다는 보장은 없습니다. 가까운 물체 뒤의 정보는 별도로 가려내야 합니다.'
 elif kind=='reconstruction':
  title='프레임의 기억을 표면의 기억으로'
  p+=photo(25,35,'과거의 선명한 관측')+photo(63,153,'현재 관측')+arrow(210,145,270,145)+surface(301,100)+txt(377,222,'표면 · 관측 이력 · 신뢰도',15,MUTED,'middle')+arrow(467,145,520,145)+photo(550,90,'현재 시점으로 조회')
  p+=line(369,239,615,239,TEAL,True)+txt(492,269,'변화한 표면의 기억은 갱신·폐기',14,MUTED,'middle')
  caption='오래된 프레임을 그대로 붙이는 것이 아니라, 현재도 유효한 표면 정보인지 확인한 뒤 사용합니다. 온라인 3D 구현은 별도 연구가 필요합니다.'
 elif kind=='lighting':
  title='고유 색은 남기고, 바꿀 조명만 조절하기'
  for x,label,fill in [(40,'고유 외관 A','#d9ad90'),(265,'조명 S','#c5c2e3'),(490,'정반사 H','#e9e5c5')]:
   p+=box(x,70,155,145,fill='#f6f7fa')+f'<ellipse cx="{x+77}" cy="135" rx="36" ry="47" fill="{fill}"/>'+txt(x+77,243,label,15,INK,'middle')
  p+=txt(230,151,'×',29,ACC,'middle')+txt(452,151,'+',29,ACC,'middle')+txt(712,151,'≈ I',23,INK,'middle')
  caption='I ≈ A × S + H는 설명을 위한 근사입니다. 어두운 눈썹과 그림자를 구분하지 못하면 밝기 보정이 질감 삭제로 이어집니다.'
 elif kind=='reflection':
  title='하나의 픽셀 안에 겹쳐 있는 두 장면'
  p+=photo(25,85,'투과층 T')+txt(192,142,'+',28,ACC,'middle')+photo(230,85,'반사층 R')+arrow(385,130,436,130)+box(458,65,241,148,fill='#ecf3f7')
  p+=f'<path d="M478 184 L533 104 L582 166 L650 92" fill="none" stroke="{TEAL}" stroke-width="6"/><path d="M479 95 L545 178 L594 98 L675 177" fill="none" stroke="{ACC}" stroke-width="6" opacity=".45"/>'+txt(579,243,'층마다 다른 움직임을 추적',15,MUTED,'middle')
  caption='반사를 줄이려면 각 층이 어떻게 움직이는지 따로 설명해야 합니다. 두 층을 다시 합쳐 입력과 같아져도 올바른 분해라는 보장은 없습니다.'
 elif kind=='flare':
  title='실제 광원과 광학 아티팩트를 구분하기'
  p+=box(34,40,370,207,fill='#202b42')
  for r,o in [(74,.07),(47,.12),(26,.2),(9,1)]:p+=f'<circle cx="330" cy="88" r="{r}" fill="#ffe5a3" opacity="{o}"/>'
  for i in range(4):p+=f'<circle cx="{264-i*47}" cy="{121+i*24}" r="{10+i*4}" fill="#74d5d1" opacity=".25"/>'
  p+=line(338,85,465,73,'#b58d37')+txt(478,78,'실제 광원 → 보존',16)+line(171,169,465,157,TEAL)+txt(478,162,'고스트·광막 → 완화',16)+txt(478,223,'포화된 정보 → 복원 제한',15,MUTED)
  caption='밝은 영역을 모두 지우는 방식은 실제 조명도 손상시킵니다. 관측이 남아 있는 영역과 신호가 사라진 영역을 구분합니다.'
 elif kind=='temporal':
  title='조명 변조와 시각 재구성은 서로 다른 문제'
  p+=txt(35,40,'8-A · 조명 flicker',17)+txt(411,40,'8-B · 중간 시각 복원',17)
  for i in range(6):p+=box(40,65+i*23,260,19,fill=['#e4e5f4','#9f9bc9','#edeef5'][i%3],stroke='none')
  p+=txt(169,235,'같은 시각의 밝기 오류를 보정',14,MUTED,'middle')
  for x,label in [(415,'t₀'),(530,'t?'),(645,'t₁')]:p+=box(x,88,75,100,label,fill='#efedf9' if label=='t?' else '#f2f5f8')
  p+=line(490,138,530,138,ACC,True)+line(605,138,645,138,ACC,True)+txt(560,235,'관측 사이의 새 시각을 추정',14,MUTED,'middle')
  caption='8-A는 프레임의 원래 시각을 유지합니다. 8-B는 출력 시각을 새로 정하므로 정답·지연·가림 처리 조건도 달라집니다.'
 elif kind=='aiisp':
  title='공통 복원 기술과 카메라별 조건을 분리하기'
  p+=box(28,63,135,66,'카메라 A')+box(28,177,135,66,'카메라 B')+arrow(174,95,275,133)+arrow(174,210,275,166)+box(290,100,198,100,'공통 복원 모델',fill='#efedf9')
  p+=box(288,24,202,47,'촬영 조건 · 모듈 정보',fill='#eaf5f4')+line(389,71,389,100,TEAL)+arrow(501,150,559,150)+photo(580,100,'같은 목표 출력')
  caption='카메라 ID만 외우게 하기보다 노출·모드·응답 조건을 명시합니다. 새 모듈에서 필요한 보정량과 화질을 함께 평가해야 합니다.'
 else:
  title='장면의 정답과 카메라의 측정을 분리하기'
  p+=photo(30,80,'장면 · 연속 움직임')+arrow(175,125,231,125)+box(245,70,206,120,'가상 카메라',fill='#efedf9')+txt(348,163,'광학 → 노출 → 센서',14,MUTED,'middle')+arrow(465,125,523,125)+grid(550,69,6,18)+txt(607,214,'입력 + 정답 + 조건',15,MUTED,'middle')
  p+=line(345,240,345,200,TEAL,True)+txt(345,270,'소량 실측으로 모델의 유효 범위를 보정',15,TEAL,'middle')
  caption='Blender RGB는 실제 센서 RAW가 아닙니다. 카메라 모델을 거친 합성 측정이며, 실제 입력과의 차이를 따로 검증해야 합니다.'
 svg=f'<svg viewBox="0 0 760 300" role="img" aria-labelledby="visual-{kind}" xmlns="http://www.w3.org/2000/svg"><title id="visual-{kind}">{esc(title)}</title>{p}</svg>'
 return f'<figure class="explain-figure"><div class="figure-heading"><span class="eyebrow">그림으로 이해하기</span><h3>{esc(title)}</h3></div><div class="diagram-scroll" tabindex="0" role="region" aria-label="확대된 개념도. 좁은 화면에서는 좌우로 스크롤할 수 있습니다.">{svg}</div><figcaption>{esc(caption)} <span>설명용 도식 · 실제 복원 결과 아님</span></figcaption></figure>'

PATH_VIS={
'a': [('영상 SR','가까운 시간의 관측','프레임 정렬·선택'),('다중 카메라','다른 렌즈의 관측','시차·가시성'),('장면 재구성','표면에 연결한 관측','기억·갱신·폐기')],
'b': [('광학 복원','모듈별 열화 파악','PSF·복원 한계'),('가상 카메라','장면과 카메라 분리','합성·실측 보정'),('조건부 AI ISP','카메라 차이를 조건화','공통 모델·적응')],
'c': [('조명 보정','질감을 지키며 조명 조절','조명 쌍·외관 보존'),('성분별 표현','변경할 성분을 분리','재합성·시간 일관성'),('반사 분리','다른 장면의 중첩 해석','층별 운동·가림')]
}
def path_figure(key):
 nodes=PATH_VIS[key];cards=''
 for i,(title,desc,asset) in enumerate(nodes):
  cards+=f'<div class="map-node"><span class="map-tag">{["출발 자산","확장 역량","후속 방향"][i]}</span><strong>{esc(title)}</strong><span>{esc(desc)}</span><small>{esc(asset)}</small></div>'
 notes={'a':'다중 카메라를 거치지 않고 단안 SR에서 장면 재구성으로 확장할 수도 있습니다.','b':'광학 제품과 가상 카메라는 병행 개발합니다. 화살표는 완료 순서가 아닌 자산의 연결입니다.','c':'성분별 표현은 조명 주제 안의 역량입니다. 반사 분리는 독립적으로 시작할 수 있는 연구 분기입니다.'}
 return '<figure class="path-visual" data-path="'+key+'"><div class="path-nodes">'+cards+'</div><figcaption>'+notes[key]+'</figcaption></figure>'
