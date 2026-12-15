"""Copy the existing ledger into an empty cloud schema, preserving IDs and acknowledgements."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from dotenv import dotenv_values
from app.storage import Store


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--source',type=Path,default=Path('data/runtime/jeruk.sqlite3'))
    args=parser.parse_args()
    private=dotenv_values('.env.cloud')
    if not private.get('DATABASE_URL'):raise SystemExit('DATABASE_URL belum diisi pada .env.cloud.')
    with sqlite3.connect(args.source.resolve().as_uri()+'?mode=ro',uri=True) as source:
        source.row_factory=sqlite3.Row
        source.execute('BEGIN')
        tables={table:[dict(row) for row in source.execute(f'SELECT * FROM {table}')] for table in
                ['settings','clients','analyses','events','calibrations','captures']}
    if tables['captures']:
        raise SystemExit('Ada koleksi foto lokal. Migrasikan objek foto ke bucket privat sebelum memindahkan metadata.')
    target=Store(Path('data/cloud-init'),private['DATABASE_URL'])
    source_ids={row['event_id'] for row in tables['events']}
    target_events=target.get_events(1_000_000)
    target_ids={row['event_id'] for row in target_events}
    if target_ids:
        if target_ids==source_ids:
            print('Semua ID hasil sumber sudah ada di cloud; tidak ada perubahan.')
            raise SystemExit(0)
        raise SystemExit('Target berisi hasil berbeda. Tidak menimpa atau menggabungkan counter secara otomatis.')
    counts={name:len(rows) for name,rows in tables.items()}
    print(json.dumps({'source_rows':counts,'target_event_count':len(target_events),'apply':args.apply}))
    if not args.apply:
        print('Dry run selesai. Gunakan --apply untuk menyalin ke schema cloud kosong.')
        raise SystemExit(0)
    with target.connect() as db:
        db.execute('BEGIN IMMEDIATE')
        if db.execute('SELECT COUNT(*) FROM events').fetchone()[0]:
            raise SystemExit('Target berubah saat migrasi. Tidak ada data ditimpa.')
        # Uncommitted source-image verification analyses are not deployment events.
        committed_ids={row['analysis_id'] for row in tables['events']}
        for table in ['clients','analyses','events','calibrations']:
            for row in tables[table]:
                if table=='analyses' and row['id'] not in committed_ids:continue
                columns=list(row)
                placeholders=','.join('?' for _ in columns)
                db.execute(f'INSERT INTO {table}('+','.join(columns)+f') VALUES ({placeholders})',tuple(row[k] for k in columns))
        for row in tables['settings']:
            if row['key'] in {'session_id','gate','calibration','synced_sequence'}:
                target.write_setting(db,row['key'],row['value'])
        db.execute("SELECT setval(pg_get_serial_sequence('events','sequence'),COALESCE(MAX(sequence),1),COUNT(*)>0) FROM events")
    actual=target.summary()
    assert actual['total']==len(tables['events'])
    report={'source_event_count':len(tables['events']),'cloud_event_count':actual['total'],
            'event_ids_preserved':True,'cloud_counts':actual['counts'],'pending':actual['pending'],
            'new_sorter_records_created':0,'source_database_modified':False}
    Path('data/verification/cloud-migration.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))
