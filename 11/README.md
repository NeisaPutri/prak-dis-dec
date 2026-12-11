# Praktikum Pertemuan 11

## Nama : NEISA PUTRI SYIFAUL QOLBY

## Nim : 255410020

## Kelas : Informatika-1

---

### Modul 11: Sistem Terdesentralisasi, Blockchain, dan Web 3.0

---

## 1. Pengantar dan Cara Kerja Blockchain

Dalam ekosistem komputasi modern, terdapat keterkaitan erat antara tiga konsep utama:

* **Sistem Terdesentralisasi:** Arsitektur jaringan yang mendistribusikan kontrol dan pengambilan keputusan ke sekumpulan *node* yang saling terhubung, tanpa bergantung pada satu otoritas pusat tunggal.
* **Blockchain:** Salah satu teknologi untuk merealisasikan sistem terdesentralisasi berupa buku besar digital terdistribusi yang terdiri atas rangkaian blok data yang saling terhubung dan dikunci menggunakan fungsi *hash* kriptografi.
* **Web 3.0:** Evolusi internet generasi ketiga yang berfokus pada desentralisasi, transparansi, dan kedaulatan penuh pengguna atas data maupun aset digitalnya dengan memanfaatkan teknologi blockchain.

### 1.1 Eksperimen Hashing SHA-256 dengan Python

Pada percobaan pertama, dilakukan pembangkitan nilai *hash* menggunakan algoritma **SHA-256** melalui modul bawaan Python (`hashlib`) terhadap dua buah string berbeda, yaitu `"UTDI"` dan `"Fakultas Teknologi Informasi"`.

![Eksperimen SHA-256 Hash](./Images/01-sha256-hash.png)

* **Pembahasan Gambar 01 (`01-sha256-hash.png`):** Terminal menampilkan eksekusi skrip Python untuk mengubah input teks menjadi representasi *hexadecimal digest* sepanjang 64 karakter (256-bit). Terlihat bahwa meskipun panjang kedua teks input berbeda jauh, panjang keluaran *hash* tetap seragam dan menghasilkan nilai yang sama sekali berbeda.

#### Jawaban Tugas 1: Simpulan Hasil Proses Hash
1. **Ukuran Keluaran Tetap (*Fixed-Length Output*):** Algoritma SHA-256 selalu menghasilkan string heksadesimal sepanjang 64 karakter (256-bit) terlepas dari seberapa pendek atau panjang teks masukan (*input*) yang diberikan.
2. **Deterministik:** Masukan yang identik akan selalu menghasilkan nilai *hash* yang persis sama setiap kali dijalankan.
3. **Efek Longsoran (*Avalanche Effect*):** Perubahan sekecil apa pun pada data input (misalnya satu huruf atau spasi) akan mengubah keseluruhan nilai *hash* secara drastis dan tidak dapat diprediksi.
4. **Satu Arah (*One-Way Cryptographic Function*):** Nilai *hash* tidak dapat didekripsi kembali untuk mengetahui teks aslinya, sehingga sangat ideal untuk menjamin integritas dan keaslian data pada blok blockchain.

---

### 1.2 Implementasi Simulasi `UtdiBlockchain`

Selanjutnya, dibangun simulasi rantai blok sederhana menggunakan Python yang terdiri atas tiga berkas utama: `CoreBlockchain.py`, `UtdiBlockchain.py`, dan `blockchain_demo_01.py`.

![Demo UtdiBlockchain](./Images/02-utdi-blockchain-demo.png)

* **Pembahasan Gambar 02 (`02-utdi-blockchain-demo.png`):** Hasil eksekusi `blockchain_demo_01.py` memperlihatkan terbentuknya tiga blok berurutan (`Blok #0` hingga `Blok #2`). Nilai `Hash Sekarang` milik `Blok #0` tercatat identik pada kolom `Hash Sebelumnya` milik `Blok #1`, dan `Hash Sekarang` milik `Blok #1` tercatat pada `Hash Sebelumnya` milik `Blok #2`, yang membuktikan mekanisme penguncian antarblok secara berantai.

#### Jawaban Tugas 2: Penjelasan Source Code `UtdiBlockchain`
1. **`CoreBlockchain.py`:** Mendefinisikan struktur dasar setiap blok melalui kelas `CoreBlockchain`. Di dalamnya terdapat atribut `idx` (nomor urut blok), `timestamp` (waktu pencatatan blok dibuat menggunakan `time.time()`), `data` (informasi transaksi yang disimpan), `previous_hash` (nilai *hash* dari blok sebelumnya sebagai pengait rantai), dan `nonce` (angka sekali pakai dalam proses kriptografi). Metode `count_hash()` menggabungkan seluruh atribut tersebut menjadi string lalu menghitung nilai SHA-256-nya sebagai identitas unik blok (`self.hash`).
2. **`UtdiBlockchain.py`:** Mengelola struktur rantai blok dalam bentuk list `self.chain`. Saat objek diinisialisasi, metode `init_genesis_block()` otomatis menciptakan blok pertama (`Blok #0` atau *Genesis Block*) dengan nilai `previous_hash` berupa `"0"`. Metode `add_block(new_data)` mengambil blok terakhir (`self.chain[-1]`), membuat blok baru yang menautkan `previous_hash` ke `last_block.hash`, lalu menambahkannya ke dalam rantai.
3. **`blockchain_demo_01.py`:** Merupakan program utama untuk menguji simulasi blockchain dengan menginstansiasi `UtdiBlockchain()`, menambahkan dua data transaksi baru menggunakan `add_block()`, serta melakukan iterasi pada `informatika_blockchain.chain` untuk mencetak seluruh detail indeks, data, *previous hash*, dan *current hash* setiap blok.

---

## 2. Pengenalan Ethereum dan Konfigurasi Wallet MetaMask

Pada tahap ini digunakan **Ethereum** sebagai jaringan *public blockchain* dan ekstensi browser **MetaMask** sebagai dompet kriptografi non-kustodial untuk mengelola kunci dan akun pengguna.

### 2.1 Instalasi Ekstensi MetaMask

![Instalasi MetaMask](./Images/03-install-metamask.png)

* **Pembahasan Gambar 03 (`03-install-metamask.png`):** Ekstensi **MetaMask** berhasil diunduh dan dipasang pada browser melalui halaman resmi ekstensi browser sehingga ikon rubah MetaMask aktif dan siap digunakan untuk mengakses aplikasi Web 3.0.

### 2.2 Pembuatan Wallet dan Pencadangan Secret Recovery Phrase

![Pembuatan Wallet MetaMask Selesai](./Images/04-metamask-wallet-ready.png)

* **Pembahasan Gambar 04 (`04-metamask-wallet-ready.png`):** Proses pembuatan dompet baru (*Create a new wallet*) berhasil diselesaikan setelah menetapkan kata sandi lokal perangkat serta menyimpan dan memverifikasi 12 kata **Secret Recovery Phrase (SRP)** secara aman.

### 2.3 Kustomisasi Nama Akun Wallet

![Penamaan Ulang Akun Wallet](./Images/05-metamask-account-rename.png)

* **Pembahasan Gambar 05 (`05-metamask-account-rename.png`):** Nama akun bawaan (`Account 1`) diubah melalui menu pengaturan akun menjadi **`wallet-neisa putri-255410020`** sesuai format identitas praktikum dengan alamat publik **`0xaba2280BB6FDB58e3f984De888437E9629326bBB`**.

### 2.4 Konfigurasi Jaringan Ethereum Sepolia Testnet

![Pemilihan Jaringan Sepolia Testnet](./Images/06-metamask-sepolia-network.png)

* **Pembahasan Gambar 06 (`06-metamask-sepolia-network.png`):** Fitur **Tampilkan jaringan pengujian** (*Show test networks*) diaktifkan pada menu jaringan MetaMask, kemudian jaringan aktif dialihkan ke **Ethereum Sepolia** agar transaksi pengujian dapat dilakukan tanpa menggunakan aset ETH bernilai nyata.

---

## 3. Pengisian Saldo Testnet Melalui Faucet (Beserta Solusi Alternatif)

Untuk memperoleh token uji coba pada jaringan Sepolia, diperlukan layanan **Faucet** yang mengirimkan dana testnet gratis ke alamat publik dompet pengguna.

### 3.1 Percobaan Permintaan Token Melalui Chainlink Faucet

![Request Token di Chainlink Faucet](./Images/07-chainlink-faucet-request.png)

* **Pembahasan Gambar 07 (`07-chainlink-faucet-request.png`):** Alamat publik dompet (`0xaba2280BB6FDB58e3f984De888437E9629326bBB`) dihubungkan dan diajukan pada halaman **Chainlink Faucet** untuk jaringan Ethereum Sepolia.
* **Kendala & Solusi Faucet Alternatif yang Digunakan:** Saat proses klaim dijalankan pada Chainlink Faucet, server mengembalikan pesan galat (*"There was an error with your request. Please try again later"*) akibat pembatasan antrean server (*rate limit*) dan proteksi anti-bot terhadap dompet baru yang belum memiliki riwayat transaksi sebelumnya. Sebagai solusi alternatif yang valid di jaringan yang sama, permintaan dialihkan ke layanan **Google Cloud Web3 Ethereum Sepolia Faucet** (`https://cloud.google.com/application/web3/faucet/ethereum/sepolia`) dengan memasukkan alamat publik dompet yang sama untuk meminta `0.05 SepoliaETH`.

### 3.2 Konfirmasi Saldo SepoliaETH Berhasil Masuk

![Saldo SepoliaETH Berhasil Masuk](./Images/08-faucet-success-balance.png)

* **Pembahasan Gambar 08 (`08-faucet-success-balance.png`):** Permintaan melalui faucet alternatif **Google Cloud Web3 Sepolia Faucet** berhasil diproses dan tercatat pada panel MetaMask akun **`wallet-neisa putri-255410020`**, di mana saldo bertambah dari `0` menjadi **`0,0500 SepoliaETH`** pada jaringan **Sepolia**.

---

## 4. Jawaban Tugas 3

### 4.1 Penjelasan Istilah Ekosistem Web 3.0 & Blockchain

1. **DApps (*Decentralized Applications*):** Aplikasi perangkat lunak yang berjalan di atas jaringan komputasi terdesentralisasi (seperti Ethereum) menggunakan *smart contract* sebagai logika *backend*-nya, bukan di atas server terpusat milik satu perusahaan. Karena bersifat terbuka dan terdistribusi, DApps tahan terhadap sensor (*censorship-resistant*) dan tidak memiliki satu titik kegagalan (*single point of failure*).
2. **NFT (*Non-Fungible Token*):** Token kriptografi unik yang tercatat di blockchain untuk merepresentasikan bukti kepemilikan dan keaslian suatu aset digital maupun fisik tertentu (seperti karya seni digital, sertifikat, item gim, atau tiket). Berbeda dengan mata uang kripto biasa yang nilainya setara dan dapat ditukar satu sama lain (*fungible*), setiap NFT memiliki identitas metadata unik sehingga tidak dapat dipertukarkan secara identik.
3. **DEX (*Decentralized Exchange*):** Platform pertukaran aset kripto yang beroperasi secara *peer-to-peer* langsung di atas blockchain tanpa perantara pihak ketiga atau lembaga kustodian terpusat. Transaksi pertukaran token pada DEX dieksekusi secara otomatis oleh *smart contract* (umumnya menggunakan mekanisme *Automated Market Maker* / kolam likuiditas), sehingga pengguna tetap memegang kendali penuh atas kunci privat dompet mereka selama bertransaksi.
4. **Tokenization (Tokenisasi):** Proses konversi hak kepemilikan atas suatu aset—baik aset dunia nyata (*Real-World Assets* seperti properti, emas, saham) maupun aset digital—menjadi representasi token digital yang dapat dicatat, dibagi kepemilikannya (*fractional ownership*), dan diperdagangkan secara transparan di atas jaringan blockchain.
5. **Stablecoins:** Jenis aset kripto yang dirancang untuk mempertahankan nilai tukar yang stabil dengan cara mematok (*pegging*) nilainya terhadap aset cadangan yang relatif stabil, seperti mata uang fiat (misalnya Dolar AS pada USDT dan USDC), komoditas emas, atau melalui mekanisme algoritma kripto. *Stablecoins* berfungsi menjembatani ekosistem kripto dengan transaksi keuangan sehari-hari tanpa terkena volatilitas harga yang ekstrem.

### 4.2 Peranti Pengembangan (*Development Tools*) untuk Membangun DApps di Ethereum

Jika akan membangun DApps di jaringan Ethereum, rangkaian peranti pengembangan yang paling ideal digunakan adalah kombinasi **Hardhat**, **Solidity**, **Ethers.js**, dan **MetaMask** dengan alasan berikut:

1. **Solidity (Bahasa Pemrograman *Smart Contract*):** Merupakan bahasa pemrograman utama yang dirancang khusus untuk menuliskan logika *smart contract* yang berjalan di atas *Ethereum Virtual Machine* (EVM), dengan dukungan tipe data statis, pewarisan (*inheritance*), serta standar token industri yang matang seperti ERC-20 dan ERC-721 (OpenZeppelin).
2. **Hardhat (Framework Pengembangan & Pengujian *Smart Contract*):**
   * **Jaringan Ethereum Lokal (*Hardhat Network*):** Menyediakan simulasi blockchain Ethereum lokal berkecepatan tinggi di komputer pengembang sehingga proses kompilasi, *deployment*, dan pengujian *smart contract* dapat dilakukan secara instan tanpa perlu menunggu konfirmasi jaringan publik atau mengeluarkan biaya *gas* sungguhan.
   * **Kemudahan *Debugging* dan Pengujian Otomatis:** Mendukung pesan galat (*stack trace*) yang jelas serta `console.log()` langsung di dalam kode Solidity, serta terintegrasi dengan framework pengujian JavaScript/TypeScript (Mocha & Chai) untuk memverifikasi keamanan kontrak sebelum dirilis ke jaringan *testnet* Sepolia maupun *mainnet*.
3. **Ethers.js (Pustaka Integrasi *Frontend* dengan Blockchain):** Merupakan pustaka JavaScript yang ringan, modular, dan aman untuk menghubungkan antarmuka web (seperti React atau Next.js) dengan *smart contract* di Ethereum, menangani pembacaan data *on-chain*, penandatanganan pesan, serta pengiriman transaksi.
4. **MetaMask (Penyedia *Wallet Provider* & Penandatanganan Transaksi):** Berfungsi sebagai jembatan interaksi antara pengguna akhir dengan DApps melalui injeksi objek `window.ethereum`, memungkinkan pengguna menghubungkan akun mereka dan menyetujui transaksi secara aman tanpa pernah mengekspos *private key* ke aplikasi web.


---















 <p align="center">

**Praktikum Pert 11 — Git dan GitHub**

*Sistem Terdistribusi dan Terdesentralisasi*

</p>