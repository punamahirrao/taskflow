import json
import math
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
TMP=ROOT/'tmp/pdfs'
OUT=ROOT/'output/pdf'
OUT.mkdir(parents=True,exist_ok=True)
meta=json.loads((TMP/'erd-meta.json').read_text())
W=12000
M=100
GAP=48
COL=(W-M*2-GAP*3)//4
SCALE=.72
HEADER=920
TOPPAD=160
PAD=42
fonts={}
def font(size,bold=False):
    k=(size,bold)
    if k not in fonts:fonts[k]=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',size)
    return fonts[k]

images=[]
for i in range(10):
    im=Image.open(TMP/f'panel-{i}.png').convert('RGBA')
    width=COL*2+GAP if i==9 else COL
    s=min(SCALE,(width-PAD*2)/im.width)
    images.append(im.resize((round(im.width*s),round(im.height*s)),Image.Resampling.LANCZOS))
row_heights=[max(images[i].height for i in range(4))+TOPPAD+PAD,
             max(images[i].height for i in range(4,8))+TOPPAD+PAD,
             max(images[8].height,images[9].height,2320)+TOPPAD+PAD]
H=HEADER+sum(row_heights)+GAP*2+200
canvas=Image.new('RGB',(W,H),'#f6f8fc')
d=ImageDraw.Draw(canvas)
def write(x,y,text,size=36,fill='#25334b',bold=False):
    d.text((x,y),text,font=font(size,bold),fill=fill)
def wrapped(x,y,text,width,size=33,fill='#42526b',bold=False,leading=1.4):
    words=text.split()
    lines=[]; current=''
    for word in words:
        trial=(current+' '+word).strip()
        if d.textlength(trial,font=font(size,bold))>width and current:
            lines.append(current);current=word
        else: current=trial
    if current:lines.append(current)
    for s in lines:
        write(x,y,s,size,fill,bold);y+=round(size*leading)
    return y
def tinted(color,amount=.94):
    c=tuple(int(color[i:i+2],16) for i in (1,3,5))
    return tuple(round(v+(255-v)*amount) for v in c)

# Title, verified scope, and cross-domain spine.
write(M,70,'TASKFLOW',116,'#102443',True)
write(M,210,'DATABASE DATA MODEL',72,'#1d385e',True)
wrapped(M,330,'Physical tables, fields and relationships from the current Taskflow code and development database.',5300,43)
write(M,505,'46 TABLES     315 COLUMNS     86 FOREIGN KEYS',43,'#1762c4',True)
write(M,585,'9 generated M:N join tables  |  10 feature areas',38)
write(M,665,'Verified 26 Nov 2026  |  SQLite + Django model metadata',34,'#61718a')
write(M,725,'Reference-inspired layout. No proposed or invented entities.',34,'#61718a')
ov=Image.open(TMP/'overview.png').convert('RGBA')
ov.thumbnail((6200,690),Image.Resampling.LANCZOS)
canvas.paste(ov,(W-M-ov.width,170),ov)
write(W-6100,75,'CORE RELATIONSHIPS  /  selected foreign keys',36,'#547093',True)

descs=[
 'Organization membership, ownership, account identity and project preferences.',
 'Project lifecycle, shared roles, project membership and access review.',
 'One work-item table, comments, history, hierarchy and task relationships.',
 'Agile boards, board membership, status-to-column mapping and workflow JSON.',
 'Sprint dates, capacity, project absences and holidays.',
 'Releases, goals, milestones and templates share the PlanningItem table.',
 'Organization-scoped files, folders and external resource links.',
 'Estimator-owned records and Taskflow import tracking; see reference notes.',
 'Per-user organization preferences and organization audit events.',
 'Actual framework tables, permission joins, admin history and migrations.',
]

def panel(i,x,y,w,h):
    p=meta['panels'][i]; color=p['color']
    d.rounded_rectangle((x,y,x+w,y+h),radius=28,fill=tinted(color),outline=tinted(color,.72),width=3)
    d.rounded_rectangle((x,y,x+w,y+14),radius=7,fill=color)
    write(x+PAD,y+30,p['title'],43,color,True)
    wrapped(x+PAD,y+92,descs[i],w-PAD*2,29,fill='#5a6981')
    im=images[i]
    px=x+(w-im.width)//2
    canvas.paste(im,(px,y+TOPPAD),im)

y=HEADER
for i in range(4):panel(i,M+i*(COL+GAP),y,COL,row_heights[0])
y+=row_heights[0]+GAP
for i in range(4,8):panel(i,M+(i-4)*(COL+GAP),y,COL,row_heights[1])
y+=row_heights[1]+GAP
panel(8,M,y,COL,row_heights[2])
panel(9,M+COL+GAP,y,COL*2+GAP,row_heights[2])

# Reading guide and implementation distinctions; all references point to existing columns.
x=M+3*(COL+GAP)
d.rounded_rectangle((x,y,x+COL,y+row_heights[2]),radius=28,fill='white',outline='#d5deeb',width=3)
tx=x+PAD; ty=y+35
write(tx,ty,'Legend & model notes',43,'#18385f',True);ty+=90
sections=[
 ('How to read the tables',[
  'PK = primary key. FK = foreign key. UQ = unique. CK = check constraint. IX = explicit model index.',
  '? = nullable. A blank marker is a regular column. Types are the current SQLite/Django database types; JSON fields are labeled explicitly.',
  'FK row "to Txx.id" identifies the target table. All 86 FKs are listed, including cross-panel and self references.',
  'Connectors show local FK relationships: parent to many children. A circle at the parent end denotes a nullable FK. A parent can have zero children.',
  '[C] CASCADE, [N] SET_NULL, [P] PROTECT are Django on_delete rules. SQLite FK actions are separate; ORM rules are not SQL ON DELETE clauses.',
 ]),
 ('Important Taskflow structures',[
  'Task.status is a text key, not a foreign key to WorkflowStatus. Task.tags and definition_done are JSON, not separate tables.',
  'Task.parent_id is a nullable self FK. blocked_by is directed; related_tasks is symmetrical in Django. Their physical joins are shown separately.',
  'PlanningItem.kind distinguishes release, goal, milestone and template. release_goals is a directed self join. Project ownership is represented through ProjectMembership roles.',
  'User.is_staff is a computed property, not a column. organization_limit is a real account column. TypographyPreference still exists in the data model.',
 ]),
 ('Estimator: IDs are not all foreign keys',[
  'T30 project_id and document_id, and T31 project_id and source_document_id, are integer references without database FKs.',
  'T30 host_run_id, document_id and T33 run_id are used by the service integration. No database FK connects these service references.',
  'T32 run_id is an actual FK to T30. Estimator models are owned by ai-estimator-backend; this development setup stores their tables in the shared SQLite database.',
 ]),
 ('Verified sources & scope',[
  'backend/accounts, projects, tasks and documents/models.py; ai-estimator-backend/runs/models.py; installed Django auth/admin/session models.',
  'Checked against db.sqlite3 table_info and foreign_key_list: every table, column and FK matches. django_migrations is read from the physical schema.',
  'Choices and defaults are Django model metadata, not necessarily database-enforced enums or SQL DEFAULT values. Standard Django field checks and automatic FK indexes are not expanded.',
  'The sample PDF supplies the visual structure only. No company, user or task record values are included.',
 ]),
]
for heading,paras in sections:
    write(tx,ty,heading,34,'#1762c4',True);ty+=55
    for s in paras:
        ty=wrapped(tx,ty,s,COL-PAD*2,29,leading=1.32)+22
    ty+=18
assert ty<y+row_heights[2]-30,(ty,y+row_heights[2])

# Useful verified notes in otherwise empty preferences panel.
nx=M+PAD
ny=y+TOPPAD+images[8].height+90
write(nx,ny,'Schema distinctions',39,'#267e80',True);ny+=75
for text in [
 'There is no independent Team table in the current schema. Organization and project membership records hold the actual membership relationships.',
 'Backlog, calendar and roadmap screens use Task fields and project data. They do not introduce separate backlog or roadmap tables.',
 'BoardColumnStatus is the explicit status-to-column join. A board can have many members through the generated board-member join.',
 'Files are represented by database metadata and storage paths. The binary files are kept in configured file storage.',
]:
    ny=wrapped(nx,ny,text,COL-PAD*2,33,leading=1.42)+40
assert ny<y+row_heights[2]-35
write(M,H-110,'TASKFLOW  /  Current schema only  /  Read at full resolution to inspect every field',36,'#60718a')
write(W-2250,H-110,'46 tables  |  315 columns  |  86 FKs',36,'#60718a')
target=OUT/'Taskflow-Detailed-Data-Model.jpeg'
canvas.save(target,'JPEG',quality=96,subsampling=0,dpi=(300,300),optimize=True)
canvas.resize((2400,round(H*2400/W)),Image.Resampling.LANCZOS).save(TMP/'taskflow-erd-preview.jpg',quality=93)
canvas.crop((M+2*(COL+GAP),HEADER,M+3*(COL+GAP)-GAP,HEADER+row_heights[0])).resize((1200,round(row_heights[0]*1200/COL))).save(TMP/'taskflow-work-items-detail.jpg',quality=94)
print(json.dumps({'file':str(target),'width':W,'height':H,'bytes':target.stat().st_size,'panel_heights':row_heights,'legend_end':ty-y},indent=2))
