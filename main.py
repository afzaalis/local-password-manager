#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     LOCAL PASSWORD MANAGER (Zero-Knowledge)                   ║
║                                                                              ║
║  Program CLI untuk menyimpan password secara aman menggunakan enkripsi       ║
║  Fernet dengan derivasi kunci berbasis PBKDF2HMAC.                           ║
║                                                                              ║
║  Fitur:                                                                       ║
║  - Enkripsi Fernet (AES-128-CBC + HMAC-SHA256)                               ║
║  - PBKDF2HMAC dengan 480.000 iterasi                                         ║
║  - Recovery Key untuk pemulihan akses                                        ║
║  - Security Questions sebagai verifikasi identitas                           ║
║                                                                              ║
║  Usage: python main.py                                                        ║
║                                                                              ║
║  Author: AI Assistant                                                         ║
║  Version: 2.0.0                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import sys

from password_manager.auth import authenticate
from password_manager.storage import load_vault
from password_manager.crypto import get_fernet
from password_manager.ui import (
    clear_screen,
    print_header,
    print_menu,
    print_error,
    wait_for_enter,
)
from password_manager.menu import (
    handle_view_passwords,
    handle_add_password,
    handle_search_password,
    handle_delete_password,
    handle_change_pin,
    validate_recovery_key_for_pin_change,
)


def main() -> None:
    """
    Fungsi utama program Password Manager.
    
    Menjalankan loop utama aplikasi setelah autentikasi berhasil.
    """
    # Autentikasi
    auth_result = authenticate()
    
    if auth_result is None:
        sys.exit(1)
    
    fernet, current_pin, recovery_key = auth_result
    
    # Load data
    try:
        data = load_vault(fernet)
    except Exception as e:
        print_error(f"Error loading vault: {e}")
        sys.exit(1)
    
    # Main loop
    while True:
        print_header()
        print_menu()
        
        choice = input("\n👉 Pilih menu [1-6]: ").strip()
        
        if choice == '1':
            handle_view_passwords(data)
            wait_for_enter()
            
        elif choice == '2':
            data = handle_add_password(fernet, data)
            wait_for_enter()
            
        elif choice == '3':
            handle_search_password(data)
            wait_for_enter()
            
        elif choice == '4':
            data = handle_delete_password(fernet, data)
            wait_for_enter()
            
        elif choice == '5':
            # Validate recovery key
            valid_key = validate_recovery_key_for_pin_change(recovery_key)
            
            if valid_key:
                recovery_key = valid_key
                result = handle_change_pin(current_pin, recovery_key)
                
                if result:
                    current_pin = result
                    fernet = get_fernet(current_pin)
            
            wait_for_enter()
            
        elif choice == '6':
            print("\n👋 Terima kasih telah menggunakan Password Manager!")
            print("   Data Anda aman terenkripsi di data.vault\n")
            break
            
        else:
            print_error("Pilihan tidak valid! Silakan pilih 1-6.")
            wait_for_enter()
        
        clear_screen()


if __name__ == "__main__":
    main()
