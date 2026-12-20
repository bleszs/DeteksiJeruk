from dataclasses import dataclass, field
from pathlib import Path
import os

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(Path(os.getenv('JERUK_ENV_FILE', str(ROOT / '.env'))))
CLASSES = {0: 'mentah', 1: 'setengah_matang', 2: 'matang'}
LABELS = {'mentah': 'Mentah', 'setengah_matang': 'Setengah matang', 'matang': 'Matang'}


def default_model():
    onnx = ROOT / 'models/jeruk11n.onnx'
    return onnx if onnx.is_file() else ROOT / 'models/best.pt'


@dataclass
class Settings:
    mode: str = field(default_factory=lambda: os.getenv('JERUK_MODE', 'local'))
    database_url: str = field(default_factory=lambda: os.getenv('DATABASE_URL', ''))
    database_schema: str = field(default_factory=lambda: os.getenv('JERUK_DATABASE_SCHEMA', 'jeruk'))
    access_code: str = field(default_factory=lambda: os.getenv('JERUK_ACCESS_CODE', ''))
    proxy_secret: str = field(default_factory=lambda: os.getenv('JERUK_PROXY_SECRET', ''))
    public_origins: str = field(default_factory=lambda: os.getenv('JERUK_PUBLIC_ORIGINS', ''))
    supabase_url: str = field(default_factory=lambda: os.getenv('SUPABASE_URL', ''))
    supabase_key: str = field(default_factory=lambda: os.getenv('SUPABASE_SERVICE_ROLE_KEY', ''))
    capture_bucket: str = field(default_factory=lambda: os.getenv('SUPABASE_STORAGE_BUCKET', 'jeruk-captures'))
    data_dir: Path = field(default_factory=lambda: Path(os.getenv('JERUK_DATA_DIR', str(ROOT / 'data/runtime'))))
    model_path: Path = field(default_factory=lambda: Path(os.getenv('JERUK_MODEL_PATH', default_model())))
    device: str = field(default_factory=lambda: os.getenv('JERUK_DEVICE', 'cpu'))
    confidence: float = 0.50
    # Opt-in for the isolated camera trial. Never relabel a YOLO result from RGB.
    check_green_color: bool = False
    image_size: int = 640
    stable_frames: int = 3
    empty_frames: int = 3
    stable_seconds: float = 0.7
    observation_gap_seconds: float = 4
    analysis_ttl: int = 90
    max_image_bytes: int = field(default_factory=lambda: (3 if os.getenv('JERUK_MODE') == 'cloud' else 5) * 1024 * 1024)
    max_pixels: int = 16_000_000
    blynk_token: str = field(default_factory=lambda: os.getenv('BLYNK_AUTH_TOKEN', ''))
    blynk_server: str = field(default_factory=lambda: os.getenv('BLYNK_SERVER', 'blynk.cloud'))

    @property
    def cloud_mode(self):
        return self.mode == 'cloud'

    def validate(self):
        if self.mode not in {'local', 'cloud'}:
            raise ValueError('JERUK_MODE harus local atau cloud.')
        if self.cloud_mode:
            self.max_image_bytes = min(self.max_image_bytes, 3 * 1024 * 1024)
            self.observation_gap_seconds = 12
            if not self.database_url.startswith(('postgres://', 'postgresql://')):
                raise ValueError('Mode cloud memerlukan DATABASE_URL PostgreSQL; tidak memakai SQLite sementara.')
            if self.model_path.suffix.lower() != '.onnx':
                raise ValueError('Mode cloud memerlukan checkpoint ONNX.')
            if len(self.access_code) < 16 or len(self.proxy_secret) < 32:
                raise ValueError('Mode cloud memerlukan kode akses minimal 16 karakter dan proxy secret minimal 32 karakter.')

