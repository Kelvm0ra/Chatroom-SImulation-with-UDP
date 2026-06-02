import socket

IP_SERVER = '0.0.0.0'
PORT_SERVER = 9999

# Tempat menyimpan data client yang aktif
tabel_client = {}  # {(ip, port): nama_user}


def kirim_ke_semua(sock_server, pesan_teks, alamat_pengirim):
    """Fungsi broadcast untuk meneruskan chat ke semua orang kecuali si pengirim"""
    for alamat_tujuan in list(tabel_client.keys()):
        if alamat_tujuan != alamat_pengirim:
            try:
                sock_server.sendto(pesan_teks.encode('utf-8'), alamat_tujuan)
            except Exception as e:
                print(f"[SERVER] Gagal kirim ke {alamat_tujuan}: {e}")


def jalankan_server():
    # Inisialisasi socket UDP
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((IP_SERVER, PORT_SERVER))
    
    print(f"[SERVER] UDP Chatroom Server berjalan di {IP_SERVER}:{PORT_SERVER}")
    print("[SERVER] Menunggu client bergabung...\n")

    while True:
        try:
            # Ambil data paket biner dan alamat pengirimnya
            data_bytes, alamat_asal = server.recvfrom(1024)
            pesan_masuk = data_data = data_bytes.decode('utf-8')

            # Logika 1: Kondisi jika ada user baru mau gabung
            if pesan_masuk.startswith("/join"):
                if " " in pesan_masuk:
                    nama_user = pesan_masuk.split(" ", 1)[1]
                else:
                    nama_user = f"{alamat_asal[0]}:{alamat_asal[1]}"
                
                tabel_client[alamat_asal] = nama_user
                print(f"[+] {nama_user} ({alamat_asal[0]}:{alamat_asal[1]}) bergabung ke chatroom")

                # Beri feedback teks selamat datang ke user tersebut
                teks_welcome = "Selamat Datang di Chatroom!"
                server.sendto(teks_welcome.encode('utf-8'), alamat_asal)

                # Beritahu semua orang di grup kalau ada anggota baru
                notif_join = f"{alamat_asal[0]} * {alamat_asal[1]} > joined"
                kirim_ke_semua(server, notif_join, alamat_asal)

            # Logika 2: Kondisi jika ada user yang ketik /quit
            elif pesan_masuk.startswith("/quit"):
                if alamat_asal in tabel_client:
                    nama_user = tabel_client[alamat_asal]
                    print(f"[-] {nama_user} ({alamat_asal[0]}:{alamat_asal[1]}) keluar dari chatroom")
                    
                    notif_quit = f"{alamat_asal[0]} * {alamat_asal[1]} > left the chatroom"
                    del tabel_client[alamat_asal]
                    kirim_ke_semua(server, notif_quit, None)

            # Logika 3: Kondisi untuk kirim chat biasa
            else:
                if alamat_asal not in tabel_client:
                    tabel_client[alamat_asal] = f"{alamat_asal[0]}:{alamat_asal[1]}"
                    print(f"[+] {alamat_asal[0]}:{alamat_asal[1]} auto-joined")

                print(f"[MSG] {alamat_asal[0]} * {alamat_asal[1]} > {pesan_masuk}")

                # Format sebaran chat: IP * Port > isi pesan
                format_chat = f"{alamat_asal[0]} * {alamat_asal[1]} > {pesan_masuk}"
                kirim_ke_semua(server, format_chat, alamat_asal)

        except Exception as error:
            print(f"[ERROR] {error}")


if __name__ == "__main__":
    jalankan_server()