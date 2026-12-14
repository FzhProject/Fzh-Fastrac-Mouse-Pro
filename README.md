# Fastrac Mouse Pro 1.0.0

Game launcher + Input Lab, terinspirasi dari tampilan video Nebula (Game / Grafis / Input), dengan desain orisinal charcoal, mint dan cyan. Edisi WebView offline untuk Android 7.0 (API 24) atau lebih baru. WebView modern disarankan.

## Isi paket
- `index.html`: website mandiri (CSS dan JavaScript sudah tertanam). Tidak perlu npm atau CDN.
- `app/`: source Android WebView Java dengan bridge native. Salinan HTML offline ada di `app/src/main/assets/index.html`.
- `.github/workflows/build-apk.yml`: build Android dengan Gradle di GitHub Actions.
- `dist/Fastrac-Mouse-Pro.apk`: APK sideload eksperimental bertanda tangan lokal v2.
- `tools/build_offline.py`: pembuat APK terbatas untuk lingkungan tanpa Android SDK; menggunakan Python dan cryptography. Build Gradle lebih direkomendasikan untuk distribusi.

## 1. Instal APK
Pindahkan `dist/Fastrac-Mouse-Pro.apk` ke Android lalu buka. Android mungkin meminta izin instal aplikasi dari sumber ini. Gunakan hanya APK dari sumber yang Anda percaya. Tidak ada izin internet, root, overlay, atau accessibility pada manifest. APK ini dibuat dan struktur ZIP serta tanda tangan kriptografinya diperiksa secara lokal, tetapi belum dipasang/dijalankan pada perangkat Android atau diverifikasi oleh apksigner resmi karena Android SDK/emulator tidak tersedia di lingkungan pembuatan. Bila instalasi gagal, gunakan build GitHub Actions berikut.

## 2. Publikasikan website ke GitHub Pages
1. Ekstrak ZIP dan buat repository GitHub baru (contoh `fastrac-mouse-pro`).
2. Upload `index.html` ke root repository. Untuk build APK otomatis, upload pula semua file source dan direktori termasuk `.github`.
3. Settings → Pages → Build and deployment → Deploy from a branch → `main` → `/ (root)` → Save.
4. Buka alamat Pages yang ditampilkan GitHub setelah deploy.

Website berjalan sebagai input tester, profil grafis, tema, dan game library. Website tidak bisa mengakses bridge Android. Tombol buka game dan pengaturan Android membutuhkan APK, bukan GitHub Pages.

## 3. Build APK standar
1. Pastikan `settings.gradle`, `build.gradle`, `app/`, `index.html`, dan `.github/workflows/build-apk.yml` ada di repository.
2. Buka Actions → Build Fastrac APK → Run workflow, atau push ke branch `main`.
3. Setelah run sukses, buka Artifacts dan pilih `Fastrac-Mouse-Pro-APK`, lalu ekstrak ZIP hasilnya.
4. Alternatif lokal: Android Studio + JDK 17, Android SDK 35, Gradle 8.9. Salin perubahan `index.html` ke `app/src/main/assets/index.html` dan jalankan `gradle assembleDebug` dari root.

APK Actions memakai debug signing key milik lingkungan build, berbeda dengan APK eksperimental dalam paket. Android dapat menolak update dari sertifikat berbeda; ekspor profil, uninstall versi lama, lalu instal versi baru jika dibutuhkan. Untuk rilis berkelanjutan gunakan signing key pribadi yang sama dan jangan unggah kunci tersebut ke repo publik. Workflow sudah disediakan tetapi belum dijalankan di GitHub dalam sesi ini.

## Fitur dan batasan
- Dark/light/system; navigasi Game, Input, Grafis, Pengaturan; responsif portrait dan landscape.
- Daftar Free Fire, Free Fire MAX, Mobile Legends dan paket custom. Launcher APK berusaha membuka game yang terpasang melalui Android PackageManager. Browser hanya mengelola daftar.
- Mode Virtual (gerakan relatif di lab) dan Kompatibilitas (posisi absolut di lab), slider prioritas respons visual, gain sensitivitas, smoothing dan DPI referensi.
- Tester pointer/mouse/touch, event per detik, tombol keyboard, reaction trainer 5 target. Event/s bukan polling rate hardware; reaction time bukan latency input perangkat.
- Preset Smooth/Balanced/Quality, target FPS dan resolusi, texture preview, piksel tajam. Semua pengaturan grafis merupakan profil referensi atau preview lokal. Terapkan sendiri melalui pengaturan resmi game.
- Bridge Android membaca RAM bebas/total, baterai, model, versi Android, refresh rate layar (bukan FPS game), dan membuka Settings/Bluetooth/Display.
- Penyimpanan profil via localStorage. Web: ekspor/impor file JSON. Android: ekspor teks melalui Android Sharesheet, impor dengan menempel JSON.
- Tidak mengubah sensitivitas, DPI, renderer, FPS, priority kernel, atau kontrol game lain. Tidak melakukan key mapping mouse/keyboard ke sentuhan dalam Free Fire. Untuk bermain dengan mouse/keyboard, dukungan harus tersedia secara resmi pada game/perangkat. Fastrac bukan emulator, virtualisasi Android, atau pengganti Nebula. Tidak ada jaminan kenaikan FPS atau pengurangan input lag.

## Pengujian
HTML telah dijalankan pada Chromium dengan viewport mobile 412x840 melalui set_content. Navigasi, tema, slider, preset, tambah game dan pengujian tombol keyboard lulus tanpa error JavaScript pada skenario tersebut. Penyimpanan persistent dan bridge native belum diuji langsung pada perangkat Android. Tidak ada pengukuran performa di Free Fire.
