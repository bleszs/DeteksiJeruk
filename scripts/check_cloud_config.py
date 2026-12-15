"""Credential-safe diagnostics for deployment configuration; never prints private values."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from dotenv import dotenv_values
from app.postgres import connect_raw


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--database',action='store_true')
    args=parser.parse_args()
    config=dotenv_values('.env.cloud')
    keys=['DATABASE_URL','JERUK_ACCESS_CODE','JERUK_PROXY_SECRET','JERUK_PUBLIC_ORIGINS',
          'BLYNK_AUTH_TOKEN','SUPABASE_URL','SUPABASE_SERVICE_ROLE_KEY']
    report={'configuration_present':{key:bool(config.get(key)) for key in keys}}
    if args.database:
        try:
            with connect_raw(config.get('DATABASE_URL','')) as connection:
                report['database_reachable']=connection.execute('SELECT 1').fetchone()[0]==1
        except Exception:
            report['database_reachable']=False
            report['error']='Database check failed; credential and connection string omitted.'
    print(json.dumps(report,indent=2))
