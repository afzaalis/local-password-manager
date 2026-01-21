"""
Modul User Interface
====================

Module ini berisi semua fungsi untuk tampilan UI di terminal,
termasuk header, menu, dan display data dengan warna.
"""

import os
from typing import List, Dict

from .styles import (
    Colors,
    init_colors,
    red,
    green,
    yellow,
    cyan,
    purple,
    white,
    dim,
    colorize,
)


# ═══════════════════════════════════════════════════════════════════════════════
#                              SCREEN UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def clear_screen() -> None:
    """Membersihkan layar terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')


def wait_for_enter(message: str = "[Tekan Enter untuk melanjutkan...]") -> None:
    """Menunggu user menekan Enter."""
    input(f"\n{dim(message)}")


# ═══════════════════════════════════════════════════════════════════════════════
#                              HEADERS & BANNERS
# ═══════════════════════════════════════════════════════════════════════════════

def print_header() -> None:
    """Menampilkan header aplikasi dengan warna."""
    init_colors()
    print()
    print(cyan("    ╔══════════════════════════════════════════════════════════════╗"))
    print(cyan("    ║") + white("              🔐 SECURE PASSWORD MANAGER 🔐                 ") + cyan("║"))
    print(cyan("    ║") + dim("                Zero-Knowledge Encryption                    ") + cyan("║"))
    print(cyan("    ╚══════════════════════════════════════════════════════════════╝"))


def print_box(title: str, width: int = 37) -> None:
    """
    Menampilkan box dengan judul berwarna.
    
    Args:
        title: Judul yang ditampilkan
        width: Lebar box
    """
    padding = (width - len(title) - 2) // 2
    print()
    print(cyan(f"┌{'─' * width}┐"))
    print(cyan("│") + white(f"{' ' * padding}{title}{' ' * (width - padding - len(title))}") + cyan("│"))
    print(cyan(f"└{'─' * width}┘"))


def print_section(title: str, instructions: List[str] = None) -> None:
    """
    Menampilkan section dengan border dan instruksi opsional.
    
    Args:
        title: Judul section
        instructions: List instruksi yang ditampilkan
    """
    width = 57
    print()
    print(cyan(f"┌{'─' * width}┐"))
    
    # Title
    padding = (width - len(title)) // 2
    print(cyan("│") + white(f"{' ' * padding}{title}{' ' * (width - padding - len(title))}") + cyan("│"))
    
    if instructions:
        print(cyan(f"├{'─' * width}┤"))
        for line in instructions:
            print(cyan("│") + f"  {line:<{width-3}}" + cyan("│"))
    
    print(cyan(f"└{'─' * width}┘"))


# ═══════════════════════════════════════════════════════════════════════════════
#                              MAIN MENU
# ═══════════════════════════════════════════════════════════════════════════════

def print_menu() -> None:
    """Menampilkan menu utama dengan warna."""
    print()
    print(purple("    ┌─────────────────────────────────────┐"))
    print(purple("    │") + white("            MENU UTAMA               ") + purple("│"))
    print(purple("    ├─────────────────────────────────────┤"))
    print(purple("    │  ") + cyan("[1]") + " 📋 Lihat Semua Password        " + purple("│"))
    print(purple("    │  ") + cyan("[2]") + " ➕ Tambah Password Baru        " + purple("│"))
    print(purple("    │  ") + cyan("[3]") + " 🔍 Cari Password               " + purple("│"))
    print(purple("    │  ") + cyan("[4]") + " 🗑️  Hapus Password              " + purple("│"))
    print(purple("    │  ") + cyan("[5]") + " 🔄 Ubah Master PIN             " + purple("│"))
    print(purple("    │  ") + cyan("[6]") + " 🚪 Keluar                       " + purple("│"))
    print(purple("    └─────────────────────────────────────┘"))


# ═══════════════════════════════════════════════════════════════════════════════
#                              DATA DISPLAY (GREEN COLOR)
# ═══════════════════════════════════════════════════════════════════════════════

def display_passwords(data: List[Dict[str, str]]) -> None:
    """
    Menampilkan daftar password dalam format tabel dengan warna hijau.
    
    Args:
        data: List of dict berisi entri password
    """
    if not data:
        print_warning("Database kosong. Belum ada password yang disimpan.")
        return
    
    print()
    print(green("    ╔════╦════════════════════╦════════════════════╦════════════════════╗"))
    print(green("    ║") + white(" No ") + green("║") + white(f" {'Layanan':<18} ") + green("║") + white(f" {'Username':<18} ") + green("║") + white(f" {'Password':<18} ") + green("║"))
    print(green("    ╠════╬════════════════════╬════════════════════╬════════════════════╣"))
    
    for idx, entry in enumerate(data, 1):
        service = entry.get('service', '-')[:18]
        username = entry.get('username', '-')[:18]
        password = entry.get('password', '-')[:18]
        
        print(green("    ║") + cyan(f" {idx:<2} ") + green("║") + 
              f" {green(service):<27} " + green("║") + 
              f" {green(username):<27} " + green("║") + 
              f" {green(password):<27} " + green("║"))
    
    print(green("    ╚════╩════════════════════╩════════════════════╩════════════════════╝"))
    print(dim(f"    Total: {len(data)} entri"))


def display_search_results(results: List[Dict[str, str]], keyword: str) -> None:
    """
    Menampilkan hasil pencarian password.
    
    Args:
        results: List hasil pencarian
        keyword: Kata kunci yang dicari
    """
    if not results:
        print_warning(f"Tidak ditemukan hasil untuk '{keyword}'")
        return
    
    display_passwords(results)
    print(green(f"    Ditemukan: {len(results)} entri"))


# ═══════════════════════════════════════════════════════════════════════════════
#                              RECOVERY KEY DISPLAY
# ═══════════════════════════════════════════════════════════════════════════════

def display_recovery_key(recovery_key: str) -> None:
    """
    Menampilkan Recovery Key dengan instruksi penyimpanan.
    
    Args:
        recovery_key: Recovery key yang akan ditampilkan
    """
    print()
    print(yellow("    ╔═══════════════════════════════════════════════════════════════╗"))
    print(yellow("    ║") + white("                  🔑 RECOVERY KEY 🔑                          ") + yellow("║"))
    print(yellow("    ╠═══════════════════════════════════════════════════════════════╣"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ║") + red("  ⚠️  PENTING: SIMPAN RECOVERY KEY INI DI TEMPAT AMAN!        ") + yellow("║"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ║") + "  Recovery Key ini adalah " + red("SATU-SATUNYA") + " cara untuk       " + yellow("║"))
    print(yellow("    ║") + "  memulihkan akses jika Anda lupa Master PIN.              " + yellow("║"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ║  ") + red("JANGAN:") + "                                                    " + yellow("║"))
    print(yellow("    ║  • Simpan di komputer yang sama                               ║"))
    print(yellow("    ║  • Bagikan ke siapapun                                        ║"))
    print(yellow("    ║  • Foto dengan HP yang tidak aman                             ║"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ║  ") + green("REKOMENDASI:") + "                                               " + yellow("║"))
    print(yellow("    ║  • Tulis di kertas dan simpan di tempat aman                  ║"))
    print(yellow("    ║  • Simpan di password manager lain                            ║"))
    print(yellow("    ║  • Simpan di brankas fisik                                    ║"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ╠═══════════════════════════════════════════════════════════════╣"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ║   🔑 ") + green(f"{recovery_key}") + "                           " + yellow("║"))
    print(yellow("    ║                                                               ║"))
    print(yellow("    ╚═══════════════════════════════════════════════════════════════╝"))


# ═══════════════════════════════════════════════════════════════════════════════
#                              MESSAGES WITH COLORS
# ═══════════════════════════════════════════════════════════════════════════════

def print_success(message: str) -> None:
    """Menampilkan pesan sukses (hijau)."""
    print(green(f"\n    ✅ {message}"))


def print_error(message: str) -> None:
    """Menampilkan pesan error (merah)."""
    print(red(f"\n    ❌ {message}"))


def print_warning(message: str) -> None:
    """Menampilkan pesan peringatan (kuning)."""
    print(yellow(f"\n    ⚠️  {message}"))


def print_info(message: str) -> None:
    """Menampilkan pesan informasi (cyan)."""
    print(cyan(f"\n    💡 {message}"))
