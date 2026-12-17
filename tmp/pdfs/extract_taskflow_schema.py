import json
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
mode = sys.argv[1]
sys.path.insert(0, str(ROOT / ('backend' if mode == 'host' else 'ai-estimator-backend')))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings.development' if mode == 'host' else 'estimator.settings'
import django
django.setup()
from django.apps import apps
from django.db import connection

tables = []
for m in apps.get_models(include_auto_created=True):
    if mode == 'estimator' and m._meta.app_label != 'runs':
        continue
    fields = []
    for f in m._meta.local_fields:
        rel = f.remote_field
        fields.append(dict(name=f.name, column=f.column, type=f.get_internal_type(),
            db_type=f.db_type(connection), null=f.null, primary_key=f.primary_key,
            unique=f.unique, max_length=f.max_length,
            default=str(f.default) if f.has_default() else None,
            choices=[str(c[0]) for c in f.choices] if f.choices else [],
            target=rel.model._meta.db_table if rel else None,
            target_column=f.target_field.column if rel else None,
            on_delete=rel.on_delete.__name__ if rel else None))
    tables.append(dict(table=m._meta.db_table, model=m._meta.label,
        app=m._meta.app_label, auto_created=bool(m._meta.auto_created), fields=fields,
        constraints=[{'name':c.name,'definition':str(c)} for c in m._meta.constraints],
        unique_together=list(m._meta.unique_together),
        indexes=[{'name':i.name,'fields':i.fields} for i in m._meta.indexes]))

db = sqlite3.connect((ROOT / 'backend/db.sqlite3').as_uri() + '?mode=ro', uri=True)
actual = {}
for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"):
    actual[name] = dict(columns=[list(r) for r in db.execute(f'PRAGMA table_info("{name}")')],
        fks=[list(r) for r in db.execute(f'PRAGMA foreign_key_list("{name}")')],
        sql=db.execute('SELECT sql FROM sqlite_master WHERE type=\'table\' AND name=?',(name,)).fetchone()[0])
out = ROOT / f'tmp/pdfs/schema-{mode}.json'
out.write_text(json.dumps({'tables':tables,'actual':actual},indent=2),encoding='utf-8')
print(json.dumps({'mode':mode,'models':len(tables),'tables':[t['table'] for t in tables],'db_tables':list(actual)},indent=2))
