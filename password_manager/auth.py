"""
Modul Authentication
====================

Module ini menangani proses autentikasi user,
termasuk login dan pembuatan vault baru.
"""

import getpass
from typing import Optional, Tuple

from cryptography.fernet import Fernet, InvalidToken

from .config import MIN_PIN_LENGTH
from .crypto import get_fernet, generate_recovery_key
from .storage import vault_exists, load_vault, save_vault, save_recovery_data
from .recovery import setup_security_questions, confirm_recovery_key, recovery_process
from .styles import (
    init_colors,
    print_intro,
    print_access_denied,
    print_access_granted,
    red,
    green,
    yellow,
    cyan,
    dim,
)
from .ui import (
    clear_screen,
    print_header,
    print_success,
    print_error,
    print_info,
)


# ═══════════════════════════════════════════════════════════════════════════════
#                              TYPE ALIASES
# ═══════════════════════════════════════════════════════════════════════════════

AuthResult = Optional[Tuple[Fernet, str, str]]


# ═══════════════════════════════════════════════════════════════════════════════
#                              NEW VAULT SETUP
# ═══════════════════════════════════════════════════════════════════════════════

def create_new_vault() -> AuthResult:
    """
    Membuat vault baru dengan Master PIN dan Recovery Key.
    
    Returns:
        Tuple (Fernet, master_pin, recovery_key) jika berhasil, None jika gagal
    """
    print(yellow("\n    📝 Vault baru terdeteksi. Buat Master PIN Anda."))
    
    pin = getpass.getpass(cyan("\n    🔑 Buat Master PIN: "))
    pin_confirm = getpass.getpass(cyan("    🔑 Konfirmasi PIN : "))
    
    if pin != pin_confirm:
        print_error("PIN tidak cocok!")
        return None
    
    if len(pin) < MIN_PIN_LENGTH:
        print_error(f"PIN minimal {MIN_PIN_LENGTH} karakter!")
        return None
    
    # Setup security questions
    security_data = setup_security_questions()
    
    # Generate recovery key
    recovery_key = generate_recovery_key()
    
    # Create Fernet instance
    fernet = get_fernet(pin)
    
    # Initialize empty vault
    save_vault(fernet, [])
    
    # Save recovery data
    save_recovery_data(recovery_key, pin, security_data)
    
    print_success("Vault berhasil dibuat!")
    
    # Show and confirm recovery key
    confirm_recovery_key(recovery_key)
    
    return (fernet, pin, recovery_key)


# ═══════════════════════════════════════════════════════════════════════════════
#                              EXISTING VAULT LOGIN
# ═══════════════════════════════════════════════════════════════════════════════

def login_existing_vault() -> AuthResult:
    """
    Login ke vault yang sudah ada.
    
    Returns:
        Tuple (Fernet, master_pin, recovery_key) jika berhasil, None jika gagal
    """
    print(dim("\n    [R] = Recovery Mode (jika lupa PIN)"))
    
    pin = getpass.getpass(cyan("\n    🔑 Master PIN: "))
    
    # Check for recovery mode
    if pin.upper() == 'R':
        return recovery_process()
    
    fernet = get_fernet(pin)
    
    try:
        # Verify PIN by loading vault
        load_vault(fernet)
        
        # Show access granted
        print_access_granted()
        
        # Recovery key will be requested when needed
        return (fernet, pin, "")
        
    except InvalidToken:
        # Show access denied with scary message
        print_access_denied()
        return None


# ═══════════════════════════════════════════════════════════════════════════════
#                              MAIN AUTHENTICATION
# ═══════════════════════════════════════════════════════════════════════════════

def authenticate() -> AuthResult:
    """
    Proses autentikasi utama.
    
    Menentukan apakah ini vault baru atau existing,
    kemudian mengarahkan ke proses yang sesuai.
    
    Returns:
        Tuple (Fernet, master_pin, recovery_key) jika berhasil, None jika gagal
    """
    clear_screen()
    init_colors()
    
    # Show intro with ASCII art
    print_intro()
    
    print(yellow("    🔒 Masukkan Master PIN untuk mengakses vault."))
    print(dim("       (Input tidak akan terlihat di layar)"))
    
    if vault_exists():
        return login_existing_vault()
    else:
        return create_new_vault()
