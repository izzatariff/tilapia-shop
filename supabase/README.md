# Pasang Tilapia Shop v5

Ikut urutan. Website v4 kekal berfungsi sehingga langkah 4.

> Branch `claude/shop-security` ialah cara lain untuk masalah yang sama. Pasang **satu sahaja**, jangan campur SQL kedua-duanya.

1. **Sediakan database.** Supabase > SQL Editor > tampal dan jalankan `migrations/20261223000001_v5_schema.sql` (sekali sahaja).
2. **Cipta akaun admin.** Supabase > Authentication > Users > *Add user*: email anda, kata laluan kuat, tandakan *Auto Confirm User*. Kemudian di SQL Editor (tukar email):
   ```sql
   insert into public.admins (user_id)
   select id from auth.users where email = 'EMAIL_ANDA';
   ```
   Hasil mesti `1 row`. Di Authentication > Sign In / Providers, matikan *Allow new users to sign up*.
3. **Cuba dahulu** di preview Vercel branch ini: buat satu order, buka pautan tracking, login admin, siapkan order itu, kemudian padam.
4. **Terbitkan:** merge ke `main`, kemudian ulang ujian di website sebenar.
5. **Kunci storan lama:** jalankan `migrations/20261223000002_lock_v4_storage.sql`. Selepas ini v4 tidak lagi berfungsi.

Semak selepas pasang: nombor telefon kedai di Admin > Set, serta harga dan stok di Admin > Produk.

- Lupa kata laluan: Supabase > Authentication > Users.
- Backup v4 tidak boleh diimport ke v5.
- Ujian automatik: `tests/run.sh` (guna database sementara, bukan yang sebenar).
