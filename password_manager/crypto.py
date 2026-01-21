"""
Modul Kriptografi
=================

Module ini berisi semua fungsi terkait enkripsi, dekripsi,
dan derivasi kunci.
"""

import os
import base64
import hashlib
import secrets
from typing import Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .config import (
    get_salt_path,
    PBKDF2_ITERATIONS,
    SALT_LENGTH,
    RECOVERY_KEY_LENGTH,
)


# ═══════════════════════════════════════════════════════════════════════════════
#                              SALT MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

def get_or_create_salt() -> bytes:
    """
    Mengambil atau membuat salt untuk derivasi kunci.
    
    Salt disimpan di file terpisah dan unik per instalasi.
    Jika file tidak ada, salt baru akan dibuat.
    
    Returns:
        Salt bytes untuk PBKDF2
    """
    salt_path = get_salt_path()
    
    if salt_path.exists():
        with open(salt_path, "rb") as f:
            return f.read()
    else:
        salt = os.urandom(SALT_LENGTH)
        with open(salt_path, "wb") as f:
            f.write(salt)
        return salt


# ═══════════════════════════════════════════════════════════════════════════════
#                              KEY DERIVATION
# ═══════════════════════════════════════════════════════════════════════════════

def derive_key(secret: str, salt_modifier: bytes = b"") -> bytes:
    """
    Menurunkan kunci enkripsi dari secret menggunakan PBKDF2HMAC.
    
    Args:
        secret: String rahasia (PIN atau Recovery Key)
        salt_modifier: Bytes tambahan untuk memodifikasi salt
        
    Returns:
        Kunci enkripsi 32 bytes yang di-encode base64 untuk Fernet
    """
    base_salt = get_or_create_salt()
    
    # Modifikasi salt jika diperlukan (untuk recovery key)
    if salt_modifier:
        salt = hashlib.sha256(base_salt + salt_modifier).digest()
    else:
        salt = base_salt
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    
    return base64.urlsafe_b64encode(kdf.derive(secret.encode()))


def derive_key_from_pin(pin: str) -> bytes:
    """
    Menurunkan kunci enkripsi dari Master PIN.
    
    Args:
        pin: Master PIN
        
    Returns:
        Kunci enkripsi untuk Fernet
    """
    return derive_key(pin)


def derive_key_from_recovery(recovery_key: str) -> bytes:
    """
    Menurunkan kunci enkripsi dari Recovery Key.
    
    Args:
        recovery_key: Recovery key
        
    Returns:
        Kunci enkripsi untuk Fernet
    """
    return derive_key(recovery_key, salt_modifier=b"recovery")


# ═══════════════════════════════════════════════════════════════════════════════
#                              FERNET INSTANCES
# ═══════════════════════════════════════════════════════════════════════════════

def get_fernet(pin: str) -> Fernet:
    """
    Membuat instance Fernet dengan kunci dari PIN.
    
    Args:
        pin: Master PIN
        
    Returns:
        Instance Fernet untuk enkripsi/dekripsi
    """
    key = derive_key_from_pin(pin)
    return Fernet(key)


def get_recovery_fernet(recovery_key: str) -> Fernet:
    """
    Membuat instance Fernet dengan kunci dari Recovery Key.
    
    Args:
        recovery_key: Recovery key
        
    Returns:
        Instance Fernet untuk enkripsi/dekripsi
    """
    key = derive_key_from_recovery(recovery_key)
    return Fernet(key)


# ═══════════════════════════════════════════════════════════════════════════════
#                              HASHING
# ═══════════════════════════════════════════════════════════════════════════════

def hash_answer(answer: str) -> str:
    """
    Hash jawaban security question dengan salt.
    
    Jawaban dinormalisasi (lowercase, strip) sebelum di-hash
    untuk menghindari kesalahan akibat kapitalisasi.
    
    Args:
        answer: Jawaban user
        
    Returns:
        Hash hex dari jawaban
    """
    salt = get_or_create_salt()
    normalized = answer.lower().strip()
    return hashlib.sha256(salt + normalized.encode()).hexdigest()


# ═══════════════════════════════════════════════════════════════════════════════
#                              KEY GENERATION
# ═══════════════════════════════════════════════════════════════════════════════

def generate_recovery_key() -> str:
    """
    Membuat Recovery Key yang aman.
    
    Format: XXXX-XXXX-XXXX-XXXX-XXXX (20 karakter + dash)
    Menggunakan karakter yang mudah dibaca (tanpa 0, O, I, l).
    
    Returns:
        Recovery key dalam format yang mudah dibaca
    """
    # Karakter yang tidak ambigu
    alphabet = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
    
    # Generate karakter random
    key_chars = ''.join(
        secrets.choice(alphabet) 
        for _ in range(RECOVERY_KEY_LENGTH)
    )
    
    # Format dengan dash setiap 4 karakter
    formatted_key = '-'.join(
        key_chars[i:i+4] 
        for i in range(0, RECOVERY_KEY_LENGTH, 4)
    )
    
    return formatted_key
