"""Local launcher; LAN camera access requires trusted TLS certificates."""
import argparse
from pathlib import Path

import uvicorn


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Jalankan JerukDeteksi di laptop.')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--cert', type=Path)
    parser.add_argument('--key', type=Path)
    args = parser.parse_args()
    if bool(args.cert) != bool(args.key):
        parser.error('--cert dan --key harus diberikan bersama.')
    if args.host not in {'127.0.0.1', 'localhost', '::1'} and not args.cert:
        parser.error('Akses jaringan HP memerlukan --cert dan --key untuk HTTPS.')
    from app.main import create_app
    app = create_app()
    print(f"JerukDeteksi: {'https' if args.cert else 'http'}://{'localhost' if args.host == '0.0.0.0' else args.host}:{args.port}")
    print('Lihat kode pairing melalui localhost di laptop. Mode LAN: masukkan kode itu pada HP.')
    print('Kamera HP dan cloud nyata harus diuji terpisah; checkpoint tidak tersedia akan ditampilkan dengan jujur.')
    uvicorn.run(app, host=args.host, port=args.port, access_log=False,
                ssl_certfile=str(args.cert) if args.cert else None,
                ssl_keyfile=str(args.key) if args.key else None,
                proxy_headers=False)
