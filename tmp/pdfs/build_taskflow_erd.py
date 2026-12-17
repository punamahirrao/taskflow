"""Render the current schema; no business records are read or exported."""
import html
import json
import re
import sqlite3
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / 'tmp/pdfs'
host = json.loads((TMP / 'schema-host.json').read_text())
est = json.loads((TMP / 'schema-estimator.json').read_text())
tables = host['tables'] + est['tables']
tables.append(dict(table='django_migrations',model='Migration recorder',app='django',auto_created=False,
    fields=[dict(name=c[1],column=c[1],db_type=c[2],type=c[2],null=not bool(c[3] or c[5]),
    primary_key=bool(c[5]),unique=bool(c[5]),default=None,choices=[],target=None,on_delete=None)
    for c in host['actual']['django_migrations']['columns']],constraints=[],unique_together=[],indexes=[]))
byname = {t['table']:t for t in tables}

def names(prefix, suffixes):
    return [prefix + s for s in suffixes.split()]

groups = [
 ('Identity & organizations','#1762c4', names('accounts_','organization user organizationmembership')),
 ('Projects & access','#7442bc', names('projects_','project projectrole projectmembership projectaccessrequest')),
 ('Work items & collaboration','#b33978', names('tasks_','task taskcomment taskhistory task_blocked_by task_related_tasks')),
 ('Boards & workflow','#c26b0d',names('tasks_','agileboard agileboard_members workflowstatus boardcolumn boardcolumnstatus')+['projects_projectworkflowgraph']),
 ('Sprints & availability','#168886',names('tasks_','sprint sprintmembercapacity projectabsence projectholiday')),
 ('Planning & approvals','#18854f',names('projects_','planningitem planningitem_tasks planningitem_release_goals releaseapproval')),
 ('Documents & resources','#326ab2',names('documents_','folder document resourcelink')),
 ('Estimator service & imports','#8650ad',names('runs_','estimationrun estimatordocument extractedrequirement')+names('tasks_','estimationimport estimationimport_tasks')),
 ('Preferences & audit','#267e80',names('accounts_','navigationpreference typographypreference auditevent')),
 ('Django authentication & support','#5e6b82',['auth_group','auth_permission','auth_group_permissions','accounts_user_groups','accounts_user_user_permissions','django_content_type','django_admin_log','django_session','django_migrations']),
]
ordered = [n for _,_,ns in groups for n in ns]
assert len(ordered) == len(set(ordered)) == len(tables) == len(host['actual'])
assert set(ordered) == set(host['actual'])
ids = {n:f'T{i:02d}' for i,n in enumerate(ordered,1)}
for n,t in byname.items():
    db = host['actual'][n]
    assert {f['column'] for f in t['fields']} == {c[1] for c in db['columns']},n
    actual_fk = {(r[3],r[2],r[4]) for r in db['fks']}
    model_fk = {(f['column'],f['target'],f['target_column']) for f in t['fields'] if f['target']}
    assert actual_fk == model_fk,(n,actual_fk,model_fk)

def esc(s): return html.escape(str(s),quote=True)
def line(s,color='#324158',size=10):
    return f'<TR><TD COLSPAN="3" ALIGN="LEFT"><FONT COLOR="{color}" POINT-SIZE="{size}">{esc(s)}</FONT></TD></TR>'

def notes(t):
    out=[]
    for fs in t['unique_together']:
        out.append('UQ ('+', '.join(fs)+')')
    for c in t['constraints']:
        definition=c['definition']
        s=definition.replace('<UniqueConstraint: ','UQ ').replace('<CheckConstraint: ','CK ')
        s=re.sub(r" name='[^']+'",'',s).removesuffix('>')
        s=s.replace('fields=','').replace('condition=','').replace('expressions=','')
        out.append(s)
    for ix in t['indexes']:
        out.append('IX ('+', '.join(ix['fields'])+')')
    for f in t['fields']:
        if f['choices']:
            out.append(f['column']+' choices: '+', '.join(f['choices']))
        if f['default'] is not None and not str(f['default']).startswith('<'):
            out.append(f['column']+' default: '+f['default'])
    return out

def card(n,color):
    t=byname[n]
    title=ids[n]+'  '+n
    rows=[f'<TR><TD COLSPAN="3" BGCOLOR="{color}" ALIGN="LEFT"><FONT COLOR="white" POINT-SIZE="14"><B>{esc(title)}</B></FONT></TD></TR>']
    rows.append(line(t['model']+(' | M:N join table' if t['auto_created'] else ''),'#67758c',10))
    rows.append('<TR><TD BGCOLOR="#edf2f8"><B>KEY</B></TD><TD BGCOLOR="#edf2f8" ALIGN="LEFT"><B>COLUMN</B></TD><TD BGCOLOR="#edf2f8" ALIGN="LEFT"><B>TYPE / RELATION</B></TD></TR>')
    for f in t['fields']:
        key='PK' if f['primary_key'] else 'FK' if f['target'] else 'UQ' if f['unique'] else '&#160;'
        typ=f['db_type']
        if f['type']=='JSONField':typ='JSON / text'
        if f['type']=='FileField':typ+=' (file path)'
        if f['null']:typ+=' ?'
        if f['unique'] and not f['primary_key']:typ+=' UQ'
        if f['target']:
            relation=f"{ids[f['target']]}.{f['target_column']} [{ {'CASCADE':'C','SET_NULL':'N','PROTECT':'P'}[f['on_delete']]}]"
            typ+=f'<BR ALIGN="LEFT"/><FONT COLOR="{color}" POINT-SIZE="10">to {relation}</FONT>'
        else:typ=esc(typ)
        rows.append(f'<TR><TD BGCOLOR="#f1f5fb"><FONT COLOR="{color}"><B>{key}</B></FONT></TD><TD PORT="{f["column"]}" ALIGN="LEFT">{esc(f["column"])}</TD><TD ALIGN="LEFT">{typ}</TD></TR>')
    ns=notes(t)
    if ns:
        rows.append(line('CONSTRAINTS / CHOICES / DEFAULTS',color,10))
        for note in ns:
            for part in textwrap.wrap(note,width=66,break_long_words=True):rows.append(line(part,size=10))
    return '<<TABLE BORDER="1" COLOR="'+color+'" CELLBORDER="0" CELLSPACING="0" CELLPADDING="5" BGCOLOR="white">'+''.join(rows)+'</TABLE>>'

panels=[]
for gi,(title,color,ns) in enumerate(groups):
    direction='LR' if gi==0 else 'TB'
    dot=['digraph G {', f'graph [rankdir={direction}, bgcolor="transparent", pad="0.12", nodesep="0.32", ranksep="0.55", splines=polyline, outputorder=edgesfirst];',
         'node [shape=plain,fontname="Courier New",fontsize=12];',
         f'edge [color="{color}88", arrowsize=0.65, penwidth=1.1,fontname="Courier New",fontsize=9];']
    for n in ns:dot.append(f'{ids[n]} [label={card(n,color)}];')
    drawn=set()
    for n in ns:
        for f in byname[n]['fields']:
            target=f['target']
            if target in ns and target!=n:
                # One explicit connector per FK, with the exact referencing column.
                dot.append(f'{ids[target]} -> {ids[n]}:{f["column"]} [arrowhead=crow, arrowtail={"odot" if f["null"] else "tee"},dir=both];')
                drawn.add((n,f['column']))
    dot.append('}')
    (TMP/f'panel-{gi}.dot').write_text('\n'.join(dot),encoding='utf-8')
    panels.append(dict(index=gi,title=title,color=color,tables=ns,count=len(ns)))

# A readable cross-domain ER overview. Each arrow is an actual FK, not a proposed entity.
overview='''digraph G {
graph [rankdir=LR,bgcolor="transparent",pad="0.1",nodesep="0.16",ranksep="0.52",splines=polyline];
node [shape=box,style="rounded,filled",fillcolor="#edf4ff",color="#a7bfdc",fontname="Segoe UI",fontsize=15,margin="0.15,0.08"];
edge [color="#6885a8",fontname="Segoe UI",fontsize=10,arrowhead=crow,arrowsize=0.7];
org[label="T01 Organization"]; usr[label="T02 User"]; mem[label="T03 OrganizationMembership"];
prj[label="T04 Project"]; task[label="T08 Task"]; board[label="T13 AgileBoard"]; sprint[label="T19 Sprint"];
plan[label="T23 PlanningItem"]; doc[label="T28 Document"];
org -> mem [label="1 : 0..*"]; usr -> mem [label="1 : 0..*"];
org -> prj [label="1 : 0..*"]; prj -> task [label="1 : 0..*"];
prj -> board [label="1 : 0..*"]; board -> sprint [label="0..1 : 0..*"];
sprint -> task [label="0..1 : 0..*"]; org -> plan [label="1 : 0..*"];
org -> doc [label="1 : 0..*"];
}'''
# Resolve overview codes from the generated table map to prevent stale labels.
code_map=dict([('T01','accounts_organization'),('T02','accounts_user'),('T03','accounts_organizationmembership'),('T04','projects_project'),('T08','tasks_task'),('T13','tasks_agileboard'),('T19','tasks_sprint'),('T23','projects_planningitem'),('T28','documents_document')])
overview=re.sub(r'T\d\d(?= )',lambda m:ids[code_map[m.group()]],overview)
(TMP/'overview.dot').write_text(overview)
meta=dict(panels=panels,ids=ids,table_count=len(tables),field_count=sum(len(t['fields']) for t in tables),fk_count=sum(bool(f['target']) for t in tables for f in t['fields']),join_count=sum(t['auto_created'] for t in tables))
(TMP/'erd-meta.json').write_text(json.dumps(meta,indent=2))
print(json.dumps(meta | {'panels':[(p['title'],p['count']) for p in panels]},indent=2))
