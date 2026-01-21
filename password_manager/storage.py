"""
Modul Storage
=============

Module ini menangani semua operasi baca/tulis ke file database
termasuk vault, recovery, dan security data.
"""

import json
from typing import List, Dict, Optional
from datetime import datetime

from cryptography.fernet import Fernet, InvalidToken

from .config import (
    get_vault_path,
    get_recovery_path,
    get_security_path,
)
from .crypto import get_fernet, get_recovery_fernet


# ═══════════════════════════════════════════════════════════════════════════════
#                              TYPE ALIASES
# ═══════════════════════════════════════════════════════════════════════════════

PasswordEntry = Dict[str, str]
PasswordList = List[PasswordEntry]
SecurityData = Dict


# ═══════════════════════════════════════════════════════════════════════════════
#                              VAULT OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

def vault_exists() -> bool:
    """Cek apakah vault sudah ada."""
    return get_vault_path().exists()


def load_vault(fernet: Fernet) -> PasswordList:
    """
    Memuat dan mendekripsi database password.
    
    Args:
        fernet: Instance Fernet dengan kunci yang benar
        
    Returns:
        List of dict berisi entri password
        
    Raises:
        InvalidToken: Jika PIN salah (dekripsi gagal)
    """
    vault_path = get_vault_path()
    
    if not vault_path.exists():
        return []
    
    with open(vault_path, "rb") as f:
        encrypted_data = f.read()
    
    decrypted_data = fernet.decrypt(encrypted_data)
    return json.loads(decrypted_data.decode())


def save_vault(fernet: Fernet, data: PasswordList) -> None:
    """
    Mengenkripsi dan menyimpan database password.
    
    Args:
        fernet: Instance Fernet dengan kunci
        data: List of dict berisi entri password
    """
    vault_path = get_vault_path()
    
    json_data = json.dumps(data, ensure_ascii=False).encode()
    encrypted_data = fernet.encrypt(json_data)
    
    with open(vault_path, "wb") as f:
        f.write(encrypted_data)


# ═══════════════════════════════════════════════════════════════════════════════
#                              RECOVERY OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

def recovery_exists() -> bool:
    """Cek apakah file recovery sudah ada."""
    return get_recovery_path().exists()


def save_recovery_data(
    recovery_key: str, 
    master_pin: str, 
    security_data: SecurityData
) -> None:
    """
    Menyimpan data pemulihan yang terenkripsi.
    
    Args:
        recovery_key: Recovery key untuk enkripsi
        master_pin: Master PIN yang akan disimpan
        security_data: Data security questions
    """
    recovery_path = get_recovery_path()
    security_path = get_security_path()
    
    # Enkripsi recovery data dengan recovery key
    recovery_fernet = get_recovery_fernet(recovery_key)
    recovery_data = {
        'master_pin': master_pin,
        'created_at': datetime.now().isoformat(),
    }
    encrypted_recovery = recovery_fernet.encrypt(
        json.dumps(recovery_data).encode()
    )
    
    with open(recovery_path, "wb") as f:
        f.write(encrypted_recovery)
    
    # Enkripsi security data dengan master PIN
    security_fernet = get_fernet(master_pin)
    encrypted_security = security_fernet.encrypt(
        json.dumps(security_data).encode()
    )
    
    with open(security_path, "wb") as f:
        f.write(encrypted_security)


def load_recovery_data(recovery_key: str) -> Optional[Dict]:
    """
    Memuat dan mendekripsi data pemulihan.
    
    Args:
        recovery_key: Recovery key untuk dekripsi
        
    Returns:
        Dict berisi master PIN atau None jika gagal
    """
    recovery_path = get_recovery_path()
    
    if not recovery_path.exists():
        return None
    
    try:
        recovery_fernet = get_recovery_fernet(recovery_key)
        
        with open(recovery_path, "rb") as f:
            encrypted_data = f.read()
        
        decrypted_data = recovery_fernet.decrypt(encrypted_data)
        return json.loads(decrypted_data.decode())
    except InvalidToken:
        return None


def load_security_data(master_pin: str) -> Optional[SecurityData]:
    """
    Memuat security questions data.
    
    Args:
        master_pin: Master PIN untuk dekripsi
        
    Returns:
        Dict berisi security questions atau None
    """
    security_path = get_security_path()
    
    if not security_path.exists():
        return None
    
    try:
        security_fernet = get_fernet(master_pin)
        
        with open(security_path, "rb") as f:
            encrypted_data = f.read()
        
        decrypted_data = security_fernet.decrypt(encrypted_data)
        return json.loads(decrypted_data.decode())
    except InvalidToken:
        return None


# ═══════════════════════════════════════════════════════════════════════════════
#                              PIN UPDATE
# ═══════════════════════════════════════════════════════════════════════════════

def update_master_pin(
    old_pin: str, 
    new_pin: str, 
    recovery_key: str
) -> bool:
    """
    Mengubah Master PIN dan memperbarui semua file terkait.
    
    Args:
        old_pin: PIN lama
        new_pin: PIN baru
        recovery_key: Recovery key untuk update
        
    Returns:
        True jika berhasil, False jika gagal
    """
    try:
        # Load dengan PIN lama
        old_fernet = get_fernet(old_pin)
        data = load_vault(old_fernet)
        security_data = load_security_data(old_pin)
        
        # Simpan dengan PIN baru
        new_fernet = get_fernet(new_pin)
        save_vault(new_fernet, data)
        
        # Update recovery data
        if security_data:
            save_recovery_data(recovery_key, new_pin, security_data)
        
        return True
    except Exception:
        return False
