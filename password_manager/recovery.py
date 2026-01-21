"""
Modul Recovery
==============

Module ini menangani semua fungsi terkait pemulihan akses,
termasuk setup dan verifikasi security questions.
"""

import getpass
from typing import Dict, Optional, Tuple

from cryptography.fernet import Fernet

from .config import (
    SECURITY_QUESTIONS,
    TOTAL_SECURITY_QUESTIONS,
    MIN_CORRECT_ANSWERS,
)
from .crypto import hash_answer, generate_recovery_key, get_fernet
from .storage import (
    save_recovery_data,
    load_recovery_data,
    load_security_data,
    update_master_pin,
    recovery_exists,
)
from .ui import (
    clear_screen,
    print_header,
    print_section,
    print_success,
    print_error,
    print_warning,
    display_recovery_key,
    wait_for_enter,
)
from .styles import green, red, yellow, cyan, dim


# ═══════════════════════════════════════════════════════════════════════════════
#                              SECURITY QUESTIONS SETUP
# ═══════════════════════════════════════════════════════════════════════════════

def setup_security_questions() -> Dict:
    """
    Setup security questions saat pembuatan vault baru.
    
    User diminta memilih 3 pertanyaan dari daftar dan
    memberikan jawaban untuk masing-masing.
    
    Returns:
        Dict berisi question indices dan hash jawaban
    """
    print_section(
        "SETUP PERTANYAAN KEAMANAN",
        [
            "Pertanyaan ini digunakan untuk verifikasi identitas",
            "saat Anda perlu memulihkan akses ke vault.",
        ]
    )
    
    print("\n📋 Pilih 3 pertanyaan keamanan:\n")
    
    for i, question in enumerate(SECURITY_QUESTIONS, 1):
        print(f"   [{i}] {question}")
    
    selected_questions = []
    answers_hash = {}
    
    while len(selected_questions) < TOTAL_SECURITY_QUESTIONS:
        try:
            remaining = TOTAL_SECURITY_QUESTIONS - len(selected_questions)
            choice = input(
                f"\n👉 Pilih pertanyaan ({remaining} lagi) "
                f"[1-{len(SECURITY_QUESTIONS)}]: "
            ).strip()
            
            idx = int(choice) - 1
            
            if idx < 0 or idx >= len(SECURITY_QUESTIONS):
                print_error("Pilihan tidak valid!")
                continue
            
            if idx in selected_questions:
                print_error("Pertanyaan sudah dipilih!")
                continue
            
            # Minta jawaban
            question = SECURITY_QUESTIONS[idx]
            print(f"\n   ❓ {question}")
            answer = input("   📝 Jawaban Anda: ").strip()
            
            if len(answer) < 2:
                print("   ❌ Jawaban terlalu pendek!")
                continue
            
            selected_questions.append(idx)
            answers_hash[str(idx)] = hash_answer(answer)
            print("   ✅ Pertanyaan berhasil ditambahkan!")
            
        except ValueError:
            print_error("Masukkan angka yang valid!")
    
    return {
        'questions': selected_questions,
        'answers': answers_hash
    }


# ═══════════════════════════════════════════════════════════════════════════════
#                              SECURITY QUESTIONS VERIFICATION
# ═══════════════════════════════════════════════════════════════════════════════

def verify_security_questions(security_data: Dict) -> bool:
    """
    Verifikasi jawaban security questions.
    
    Args:
        security_data: Dict berisi questions dan hash jawaban
        
    Returns:
        True jika minimal 2 dari 3 jawaban benar
    """
    print_section(
        "VERIFIKASI IDENTITAS",
        [
            "Jawab pertanyaan keamanan untuk memverifikasi",
            "bahwa Anda adalah pemilik vault ini.",
        ]
    )
    
    questions = security_data.get('questions', [])
    answers = security_data.get('answers', {})
    
    correct_count = 0
    
    for i, q_idx in enumerate(questions, 1):
        question = SECURITY_QUESTIONS[q_idx]
        print(f"\n❓ Pertanyaan {i}: {question}")
        answer = input("📝 Jawaban Anda: ").strip()
        
        if hash_answer(answer) == answers.get(str(q_idx)):
            correct_count += 1
            print(green("   ✅ Benar!"))
        else:
            print(red("   ❌ Salah!"))
    
    print(f"\n📊 Hasil: {correct_count}/{TOTAL_SECURITY_QUESTIONS} jawaban benar")
    
    if correct_count >= MIN_CORRECT_ANSWERS:
        print_success("Verifikasi berhasil!")
        return True
    else:
        print_error(
            f"Verifikasi gagal! Minimal {MIN_CORRECT_ANSWERS} jawaban harus benar."
        )
        return False


# ═══════════════════════════════════════════════════════════════════════════════
#                              RECOVERY PROCESS
# ═══════════════════════════════════════════════════════════════════════════════

def recovery_process() -> Optional[Tuple[Fernet, str, str]]:
    """
    Proses pemulihan akses menggunakan Recovery Key.
    
    Returns:
        Tuple (Fernet, master_pin, recovery_key) jika berhasil, None jika gagal
    """
    clear_screen()
    print_header()
    
    print_section(
        "PEMULIHAN AKSES",
        [
            "Gunakan Recovery Key yang Anda simpan saat membuat",
            "vault untuk memulihkan akses.",
        ]
    )
    
    if not recovery_exists():
        print_error("File recovery tidak ditemukan!")
        print("   Vault ini mungkin dibuat sebelum fitur recovery tersedia,")
        print("   atau file recovery.vault telah dihapus.")
        return None
    
    # Minta recovery key
    print("\n🔑 Masukkan Recovery Key (format: XXXX-XXXX-XXXX-XXXX-XXXX)")
    recovery_key = input("   Recovery Key: ").strip().upper()
    
    # Coba load recovery data
    recovery_data = load_recovery_data(recovery_key)
    
    if recovery_data is None:
        print_error("Recovery Key tidak valid!")
        return None
    
    master_pin = recovery_data.get('master_pin')
    
    # Load security questions untuk verifikasi
    security_data = load_security_data(master_pin)
    
    if security_data is None:
        print_warning("Data pertanyaan keamanan tidak ditemukan.")
        print("   Melanjutkan tanpa verifikasi tambahan...")
    else:
        # Verifikasi dengan security questions
        if not verify_security_questions(security_data):
            print("\n⛔ Akses ditolak! Verifikasi identitas gagal.")
            return None
    
    # Berhasil - tanyakan apakah ingin reset PIN
    print_success("Recovery berhasil!")
    print("\n" + "─" * 50)
    reset_choice = input("🔄 Apakah Anda ingin membuat PIN baru? (y/n): ").strip().lower()
    
    if reset_choice == 'y':
        new_pin = getpass.getpass("\n🔑 Masukkan PIN baru    : ")
        confirm_pin = getpass.getpass("🔑 Konfirmasi PIN baru  : ")
        
        if new_pin != confirm_pin:
            print_error("PIN tidak cocok! Menggunakan PIN lama.")
        elif len(new_pin) < 4:
            print_error("PIN minimal 4 karakter! Menggunakan PIN lama.")
        else:
            if update_master_pin(master_pin, new_pin, recovery_key):
                print_success("PIN berhasil diubah!")
                master_pin = new_pin
            else:
                print_error("Gagal mengubah PIN. Menggunakan PIN lama.")
    
    # Tampilkan PIN saat ini
    print("\n" + "═" * 50)
    print("🔐 Master PIN Anda saat ini:", master_pin)
    print("   (Catat dan hapus dari layar segera!)")
    print("═" * 50)
    
    wait_for_enter("[Tekan Enter setelah Anda mencatat PIN...]")
    clear_screen()
    
    fernet = get_fernet(master_pin)
    return (fernet, master_pin, recovery_key)


# ═══════════════════════════════════════════════════════════════════════════════
#                              RECOVERY KEY CONFIRMATION
# ═══════════════════════════════════════════════════════════════════════════════

def confirm_recovery_key(recovery_key: str) -> None:
    """
    Menampilkan dan mengkonfirmasi Recovery Key.
    
    User harus mengetik ulang key untuk memastikan
    mereka sudah mencatatnya dengan benar.
    
    Args:
        recovery_key: Recovery key yang perlu dikonfirmasi
    """
    display_recovery_key(recovery_key)
    
    print("\n📋 Konfirmasi Recovery Key (ketik ulang untuk memastikan):")
    confirmation = input("   ").strip().upper()
    
    while confirmation != recovery_key:
        print("   ❌ Tidak cocok! Ketik ulang Recovery Key:")
        confirmation = input("   ").strip().upper()
    
    print("\n   ✅ Recovery Key dikonfirmasi!")
