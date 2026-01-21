"""
Konfigurasi dan Konstanta
=========================

Module ini berisi semua konfigurasi dan konstanta yang digunakan
oleh Password Manager.
"""

from pathlib import Path


# ═══════════════════════════════════════════════════════════════════════════════
#                              FILE PATHS
# ═══════════════════════════════════════════════════════════════════════════════

def get_base_path() -> Path:
    """
    Mendapatkan path direktori root aplikasi.
    
    Returns:
        Path ke direktori parent dari package ini
    """
    return Path(__file__).parent.parent.resolve()


# Nama file database terenkripsi
VAULT_FILE = "data.vault"

# Salt file untuk PBKDF2
SALT_FILE = "salt.key"

# File untuk recovery data
RECOVERY_FILE = "recovery.vault"

# File untuk security questions
SECURITY_FILE = "security.vault"


# ═══════════════════════════════════════════════════════════════════════════════
#                              SECURITY SETTINGS
# ═══════════════════════════════════════════════════════════════════════════════

# Jumlah iterasi PBKDF2 (standar OWASP 2023)
PBKDF2_ITERATIONS = 480_000

# Panjang salt dalam bytes
SALT_LENGTH = 32

# Panjang Recovery Key (karakter)
RECOVERY_KEY_LENGTH = 20

# Minimal panjang PIN
MIN_PIN_LENGTH = 4

# Minimal jawaban security question yang benar untuk recovery
MIN_CORRECT_ANSWERS = 2

# Total security questions yang harus dijawab
TOTAL_SECURITY_QUESTIONS = 3


# ═══════════════════════════════════════════════════════════════════════════════
#                              SECURITY QUESTIONS
# ═══════════════════════════════════════════════════════════════════════════════

SECURITY_QUESTIONS = [
    "Siapa nama lengkap ibu kandung Anda?",
    "Di kota mana Anda dilahirkan?",
    "Apa nama hewan peliharaan pertama Anda?",
    "Apa nama sekolah dasar Anda?",
    "Siapa nama sahabat masa kecil Anda?",
    "Apa makanan favorit Anda?",
    "Apa nama jalan tempat Anda tumbuh besar?",
    "Apa merek kendaraan pertama Anda?",
]


# ═══════════════════════════════════════════════════════════════════════════════
#                              FILE PATH HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def get_vault_path() -> Path:
    """Path ke file vault utama."""
    return get_base_path() / VAULT_FILE


def get_salt_path() -> Path:
    """Path ke file salt."""
    return get_base_path() / SALT_FILE


def get_recovery_path() -> Path:
    """Path ke file recovery."""
    return get_base_path() / RECOVERY_FILE


def get_security_path() -> Path:
    """Path ke file security questions."""
    return get_base_path() / SECURITY_FILE
