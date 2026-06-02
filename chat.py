import socket
import threading

IP_TUJUAN = '127.0.0.1'
PORT_TUJUAN = 9999


def fungsi_terima_pesan(sock_client):
    """Thread khusus yang kerjaannya standby menerima data dari server"""
    while True:
        try:
            data_bytes, _ = sock_client.recvfrom(1024)
            pesan_diterima = data_bytes.decode('utf-8')
            print(f"\n{pesan_diterima}")
            print(">> ", end="", flush=True)
        except OSError:
            # Menangani jika socket ditutup lewat command /quit
            break
        except Exception as e:
            print(f"\n[ERROR] {e}")
            break


def jalankan_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    nama_kamu = input("Masukkan nama Anda: ").strip()
    if not nama_kamu:
        nama_kamu = "Anonymous"

    # Kirim instruksi awal ke server agar terdaftar
    cmd_join = f"/join {nama_kamu}"
    client.sendto(cmd_join.encode('utf-8'), (IP_TUJUAN, PORT_TUJUAN))

    # Cek koneksi awal dari server (pesan welcome)
    try:
        data_bytes, _ = client.recvfrom(1024)
        pesan_welcome = data_bytes.decode('utf-8')
        print(f"\n{pesan_welcome}")
        print("-" * 40)
        print("Ketik pesan lalu tekan Enter untuk mengirim")
        print("Ketik /quit untuk keluar")
        print("-" * 40)
    except Exception as err:
        print(f"[ERROR] Tidak bisa terhubung ke server: {err}")
        client.close()
        return

    # Membuat dan menjalankan thread latar belakang untuk menerima chat
    thread_penerima = threading.Thread(target=fungsi_terima_pesan, args=(client,), daemon=True)
    thread_penerima.start()

    # Loop utama untuk menangani ketikan input chat dari user
    while True:
        try:
            input_user = input(">> ")
            if input_user.strip() == "":
                continue

            if input_user.strip() == "/quit":
                client.sendto("/quit".encode('utf-8'), (IP_TUJUAN, PORT_TUJUAN))
                print("Keluar dari chatroom. Sampai jumpa!")
                break

            # Kirim teks ke server
            client.sendto(input_user.encode('utf-8'), (IP_TUJUAN, PORT_TUJUAN))

        except KeyboardInterrupt:
            # Mengantisipasi jika user menekan Ctrl+C di terminal
            client.sendto("/quit".encode('utf-8'), (IP_TUJUAN, PORT_TUJUAN))
            print("\nKeluar dari chatroom. Sampai jumpa!")
            break

    client.close()


if __name__ == "__main__":
    jalankan_client()