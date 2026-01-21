"""
Modul Menu Handlers
===================

Module ini berisi semua handler untuk menu utama aplikasi,
termasuk operasi CRUD password dan perubahan PIN.
"""

import getpass
from typing import List, Dict, Optional

from cryptography.fernet import Fernet

from .config import MIN_PIN_LENGTH
from .storage import (
    save_vault,
    load_recovery_data,
    update_master_pin,
)
from .ui import (
    print_box,
    display_passwords,
    display_search_results,
    print_success,
    print_error,
    print_warning,
)


# ═══════════════════════════════════════════════════════════════════════════════
#                              TYPE ALIASES
# ═══════════════════════════════════════════════════════════════════════════════

PasswordEntry = Dict[str, str]
PasswordList = List[PasswordEntry]


# ═══════════════════════════════════════════════════════════════════════════════
#                              VIEW PASSWORDS
# ═══════════════════════════════════════════════════════════════════════════════

def handle_view_passwords(data: PasswordList) -> None:
    """
    Handler untuk menu View Passwords.
    
    Args:
        data: List entri password
    """
    display_passwords(data)


# ═══════════════════════════════════════════════════════════════════════════════
#                              ADD PASSWORD
# ═══════════════════════════════════════════════════════════════════════════════

def handle_add_password(
    fernet: Fernet, 
    data: PasswordList
) -> PasswordList:
    """
    Handler untuk menu Add Password.
    
    Args:
        fernet: Instance Fernet untuk enkripsi
        data: List entri password
        
    Returns:
        Data yang sudah diperbarui
    """
    print_box("TAMBAH PASSWORD BARU")
    
    service = input("📌 Nama Layanan    : ").strip()
    username = input("👤 Username/Email  : ").strip()
    password = getpass.getpass("🔑 Password        : ").strip()
    
    if not service or not password:
        print_error("Layanan dan Password tidak boleh kosong!")
        return data
    
    new_entry: PasswordEntry = {
        'service': service,
        'username': username,
        'password': password
    }
    
    data.append(new_entry)
    save_vault(fernet, data)
    
    print_success(f"Password untuk '{service}' berhasil ditambahkan!")
    return data


# ═══════════════════════════════════════════════════════════════════════════════
#                              SEARCH PASSWORD
# ═══════════════════════════════════════════════════════════════════════════════

def handle_search_password(data: PasswordList) -> None:
    """
    Handler untuk menu Search Password.
    
    Args:
        data: List entri password
    """
    if not data:
        print_warning("Database kosong. Belum ada password yang disimpan.")
        return
    
    print_box("CARI PASSWORD")
    
    keyword = input("🔍 Masukkan kata kunci: ").strip().lower()
    
    if not keyword:
        print_error("Kata kunci tidak boleh kosong!")
        return
    
    results = [
        entry for entry in data 
        if keyword in entry.get('service', '').lower() or 
           keyword in entry.get('username', '').lower()
    ]
    
    display_search_results(results, keyword)


# ═══════════════════════════════════════════════════════════════════════════════
#                              DELETE PASSWORD
# ═══════════════════════════════════════════════════════════════════════════════

def handle_delete_password(
    fernet: Fernet, 
    data: PasswordList
) -> PasswordList:
    """
    Handler untuk menu Delete Password.
    
    Args:
        fernet: Instance Fernet untuk enkripsi
        data: List entri password
        
    Returns:
        Data yang sudah diperbarui
    """
    if not data:
        print_warning("Database kosong. Tidak ada yang bisa dihapus.")
        return data
    
    print_box("HAPUS PASSWORD")
    display_passwords(data)
    
    try:
        idx = int(input(
            "\n🗑️  Masukkan nomor entri yang ingin dihapus (0 untuk batal): "
        ))
        
        if idx == 0:
            print("❎ Penghapusan dibatalkan.")
            return data
        
        if idx < 1 or idx > len(data):
            print_error("Nomor tidak valid!")
            return data
        
        entry = data[idx - 1]
        confirm = input(
            f"\n⚠️  Yakin hapus '{entry['service']}'? (y/n): "
        ).strip().lower()
        
        if confirm == 'y':
            deleted = data.pop(idx - 1)
            save_vault(fernet, data)
            print_success(f"'{deleted['service']}' berhasil dihapus!")
        else:
            print("❎ Penghapusan dibatalkan.")
            
    except ValueError:
        print_error("Input tidak valid! Masukkan angka.")
    
    return data


# ═══════════════════════════════════════════════════════════════════════════════
#                              CHANGE MASTER PIN
# ═══════════════════════════════════════════════════════════════════════════════

def handle_change_pin(
    current_pin: str, 
    recovery_key: str
) -> Optional[str]:
    """
    Handler untuk menu Change Master PIN.
    
    Args:
        current_pin: PIN saat ini
        recovery_key: Recovery key untuk update
        
    Returns:
        PIN baru jika berhasil, None jika gagal/dibatalkan
    """
    print_box("UBAH MASTER PIN")
    
    # Verifikasi PIN lama
    old_pin = getpass.getpass("\n🔐 Masukkan PIN saat ini: ")
    
    if old_pin != current_pin:
        print_error("PIN saat ini salah!")
        return None
    
    # Input PIN baru
    new_pin = getpass.getpass("🔑 Masukkan PIN baru    : ")
    confirm_pin = getpass.getpass("🔑 Konfirmasi PIN baru  : ")
    
    if new_pin != confirm_pin:
        print_error("PIN baru tidak cocok!")
        return None
    
    if len(new_pin) < MIN_PIN_LENGTH:
        print_error(f"PIN minimal {MIN_PIN_LENGTH} karakter!")
        return None
    
    if new_pin == old_pin:
        print_error("PIN baru tidak boleh sama dengan PIN lama!")
        return None
    
    if update_master_pin(old_pin, new_pin, recovery_key):
        print_success("Master PIN berhasil diubah!")
        return new_pin
    else:
        print_error("Gagal mengubah PIN.")
        return None


def validate_recovery_key_for_pin_change(recovery_key: str) -> Optional[str]:
    """
    Memvalidasi recovery key sebelum mengubah PIN.
    
    Jika recovery key belum tersedia di session, minta user
    untuk memasukkannya.
    
    Args:
        recovery_key: Recovery key dari session (bisa kosong)
        
    Returns:
        Recovery key yang valid, atau None jika gagal
    """
    if recovery_key:
        return recovery_key
    
    print_warning("Untuk mengubah PIN, masukkan Recovery Key terlebih dahulu.")
    input_key = input("🔑 Recovery Key: ").strip().upper()
    
    if load_recovery_data(input_key) is None:
        print_error("Recovery Key tidak valid!")
        return None
    
    return input_key
