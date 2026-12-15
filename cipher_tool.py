import base64
import getpass
import hashlib
import os
from datetime import datetime

try:
    from cryptography.fernet import Fernet, InvalidToken
    HAS_CRYPTOGRAPHY = True
except ImportError:
    HAS_CRYPTOGRAPHY = False


LOG_FILE = "cipher_activity.log.txt"


def derive_fernet_key(secret: str) -> bytes:
    """Tạo khóa Fernet 32-byte chuẩn base64 từ mật khẩu/khóa bất kỳ của người dùng."""
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def prompt_secret(label: str = "Nhập khóa bí mật (key/passphrase): ") -> str:
    """Nhập khóa bí mật an toàn (ẩn ký tự khi gõ trên terminal)."""
    try:
        return getpass.getpass(label).strip()
    except Exception:
        return input(label).strip()


def write_log(action: str, mode: str, status: str, detail: str = "") -> None:
    """Ghi nhật ký hoạt động ra file .txt theo định dạng dễ đọc."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    safe_detail = detail.replace("\n", " | ")
    line = f"[{timestamp}] [{mode.upper()}] [{action.upper()}] [{status}] {safe_detail}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)


def encrypt_text(plain_text: str, secret: str) -> str:
    """Mã hóa chuỗi văn bản và trả về bản mã dạng chuỗi UTF-8."""
    if HAS_CRYPTOGRAPHY:
        key = derive_fernet_key(secret)
        token = Fernet(key).encrypt(plain_text.encode("utf-8"))
        return token.decode("utf-8")

    # Phương án dự phòng (XOR + Base64) nếu chưa cài gói cryptography
    key_bytes = hashlib.sha256(secret.encode("utf-8")).digest()
    raw = plain_text.encode("utf-8")
    xored = bytes(b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(raw))
    return "FALLBACK:" + base64.urlsafe_b64encode(xored).decode("utf-8")


def decrypt_text(cipher_text: str, secret: str) -> str:
    """Giải mã chuỗi bản mã về văn bản gốc."""
    if cipher_text.startswith("FALLBACK:"):
        payload = base64.urlsafe_b64decode(cipher_text[len("FALLBACK:"):].encode("utf-8"))
        key_bytes = hashlib.sha256(secret.encode("utf-8")).digest()
        plain_bytes = bytes(b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(payload))
        return plain_bytes.decode("utf-8")

    if not HAS_CRYPTOGRAPHY:
        raise RuntimeError(
            "Bản mã định dạng Fernet yêu cầu cài thư viện 'cryptography' (pip install cryptography)."
        )

    key = derive_fernet_key(secret)
    try:
        plain = Fernet(key).decrypt(cipher_text.encode("utf-8"))
        return plain.decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Khóa bí mật không đúng hoặc bản mã đã bị chỉnh sửa.") from exc


def handle_text_encrypt() -> None:
    text = input("Nhập nội dung cần mã hóa: ").strip()
    secret = prompt_secret()
    if not text or not secret:
        print("(!) Nội dung và khóa bí mật không được để trống.")
        return

    encrypted = encrypt_text(text, secret)
    print("\n--- KẾT QUẢ MÃ HÓA ---")
    print(encrypted)
    write_log("encrypt", "text", "SUCCESS", f"length={len(text)} -> cipher_len={len(encrypted)}")
    print(f"(i) Đã lưu log vào '{LOG_FILE}'.")


def handle_text_decrypt() -> None:
    cipher_text = input("Nhập chuỗi đã mã hóa: ").strip()
    secret = prompt_secret()
    if not cipher_text or not secret:
        print("(!) Bản mã và khóa bí mật không được để trống.")
        return

    try:
        decrypted = decrypt_text(cipher_text, secret)
        print("\n--- KẾT QUẢ GIẢI MÃ ---")
        print(decrypted)
        write_log("decrypt", "text", "SUCCESS", f"recovered_len={len(decrypted)}")
        print(f"(i) Đã lưu log vào '{LOG_FILE}'.")
    except Exception as err:
        print(f"(!) Lỗi giải mã: {err}")
        write_log("decrypt", "text", "FAILED", str(err))


def handle_file_encrypt() -> None:
    src_path = input("Nhập đường dẫn file nguồn (.txt, .json, ...): ").strip().strip('"')
    secret = prompt_secret()
    if not os.path.isfile(src_path) or not secret:
        print("(!) File không tồn tại hoặc thiếu khóa bí mật.")
        return

    out_path = src_path + ".enc.txt"
    with open(src_path, "r", encoding="utf-8") as f:
        content = f.read()

    encrypted = encrypt_text(content, secret)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(encrypted)

    print(f"(+) Đã mã hóa file thành công -> '{out_path}'")
    write_log("encrypt", "file", "SUCCESS", f"src={os.path.basename(src_path)} out={os.path.basename(out_path)}")


def handle_file_decrypt() -> None:
    enc_path = input("Nhập đường dẫn file đã mã hóa (.enc.txt): ").strip().strip('"')
    secret = prompt_secret()
    if not os.path.isfile(enc_path) or not secret:
        print("(!) File không tồn tại hoặc thiếu khóa bí mật.")
        return

    out_path = enc_path + ".dec.txt"
    try:
        with open(enc_path, "r", encoding="utf-8") as f:
            cipher_text = f.read().strip()

        decrypted = decrypt_text(cipher_text, secret)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(decrypted)

        print(f"(+) Đã giải mã file thành công -> '{out_path}'")
        write_log("decrypt", "file", "SUCCESS", f"src={os.path.basename(enc_path)} out={os.path.basename(out_path)}")
    except Exception as err:
        print(f"(!) Lỗi giải mã file: {err}")
        write_log("decrypt", "file", "FAILED", f"src={os.path.basename(enc_path)} reason={err}")


def view_logs() -> None:
    print(f"\n=== NHẬT KÝ HOẠT ĐỘNG ({LOG_FILE}) ===")
    if not os.path.isfile(LOG_FILE):
        print("(Chưa có bản ghi log nào.)")
        return
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        print(f.read())


def print_menu() -> None:
    engine = "Fernet (AES-128-CBC + HMAC-SHA256)" if HAS_CRYPTOGRAPHY else "Fallback (XOR + SHA256)"
    print("\n==========================================")
    print("       MINI CIPHER CLI - MÃ HÓA & GIẢI MÃ")
    print(f"       Chế độ bảo mật: {engine}")
    print("==========================================")
    print("1. Mã hóa văn bản (Text)")
    print("2. Giải mã văn bản (Text)")
    print("3. Mã hóa file văn bản -> .enc.txt")
    print("4. Giải mã file .enc.txt -> .dec.txt")
    print("5. Xem file log (.txt)")
    print("0. Thoát chương trình")
    print("------------------------------------------")


def main() -> None:
    while True:
        print_menu()
        choice = input("Chọn chức năng (0-5): ").strip()
        if choice == "1":
            handle_text_encrypt()
        elif choice == "2":
            handle_text_decrypt()
        elif choice == "3":
            handle_file_encrypt()
        elif choice == "4":
            handle_file_decrypt()
        elif choice == "5":
            view_logs()
        elif choice == "0":
            print("Tạm biệt Hoàng! Hẹn gặp lại.")
            break
        else:
            print("(!) Lựa chọn không hợp lệ, vui lòng nhập từ 0 đến 5.")


if __name__ == "__main__":
    main()
