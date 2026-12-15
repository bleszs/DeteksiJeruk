"""Generate a project-local development CA and server certificate. Installs nothing."""
import argparse
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID


def generate(ip, output):
    ip_address(ip)
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise SystemExit('Folder sertifikat sudah berisi berkas; gunakan folder baru agar tidak menimpa trust lama.')
    now = datetime.now(timezone.utc)
    root_key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    root_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'JerukDeteksi Development CA')])
    root = (x509.CertificateBuilder().subject_name(root_name).issuer_name(root_name)
            .public_key(root_key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now-timedelta(minutes=5)).not_valid_after(now+timedelta(days=365))
            .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
            .add_extension(x509.KeyUsage(digital_signature=True, content_commitment=False, key_encipherment=False,
                                        data_encipherment=False, key_agreement=False, key_cert_sign=True,
                                        crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
            .sign(root_key, hashes.SHA256()))
    server_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    server_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'JerukDeteksi Local Server')])
    cert = (x509.CertificateBuilder().subject_name(server_name).issuer_name(root_name)
            .public_key(server_key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now-timedelta(minutes=5)).not_valid_after(now+timedelta(days=90))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName('localhost'), x509.IPAddress(ip_address(ip)),
                                                       x509.IPAddress(ip_address('127.0.0.1'))]), critical=False)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .sign(root_key, hashes.SHA256()))
    for name, key in [('ca.key', root_key), ('server.key', server_key)]:
        (output/name).write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    (output/'ca.crt').write_bytes(root.public_bytes(serialization.Encoding.PEM))
    (output/'server.crt').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    print(f'Sertifikat dibuat di {output}. Tidak ada trust store yang diubah.')
    print('Pasang hanya ca.crt pada perangkat demo yang Anda kelola; jangan pernah membagikan ca.key/server.key.')
    print(f'HTTPS Android: https://{ip}:8443 (setelah CA dipercaya).')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--ip', required=True, help='IP LAN laptop yang akan diakses HP')
    parser.add_argument('--output', type=Path, default=Path('data/tls'))
    args = parser.parse_args()
    generate(args.ip, args.output)
