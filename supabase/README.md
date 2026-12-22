# Pasang kemas kini login admin

Ikut urutan ini. Kedai terus berfungsi sepanjang proses. **Export Backup JSON dahulu** (Admin > Settings).

1. **Sediakan:** Supabase > SQL Editor > jalankan `1_prepare.sql`.
2. **Cipta admin:** Supabase > Authentication > Users > *Add user* (email anda, kata laluan kuat, *Auto Confirm*).
   Kemudian dalam SQL Editor (ganti email):
   ```sql
   insert into public.shop_admins select id from auth.users where email = 'EMAIL_ANDA' on conflict do nothing;
   ```
   Di Authentication > Sign In / Providers, matikan *Allow new users to sign up*.
3. **Terbitkan kod baharu** (merge ke `main`) dan pastikan anda boleh login di laman sebenar.
4. **Kunci:** jalankan `2_lock.sql`. Skrip berhenti sendiri jika belum ada admin.
5. **Semak:** buat satu order ujian tanpa login, buka pautan tracking, dan lihat order itu dalam panel admin.

Selepas langkah 4, versi lama laman tidak lagi berfungsi; jangan rollback kod tanpa berbincang dahulu.
Order lama kekal boleh disemak melalui pautan lama, tetapi tanpa nama pelanggan.
Tukar kata laluan kemudian: Admin > Settings. Lupa kata laluan: Supabase > Authentication > Users.
