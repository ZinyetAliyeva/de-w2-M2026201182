# Həftə 2 — Çirkli datanın təmizlənməsi
**Zinyət Əliyeva • M2026201182 • M656a4**

Müəllimin təqdim etdiyi fərdi tapşırıq PDF-i və dəyişdirilməmiş `gen_w2.py` əsasında hazırlanmış təkrarlana bilən laboratoriya. Generator ID-ni int kimi oxuduğu üçün M prefiksindən sonrakı rəqəmlər istifadə olunur.

## İcra
```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python gen_w2.py 2026201182
python -m unittest discover -s tests -v
python -m src.run_lab
```

Şifahi müdafiə üçün nümunə: `python -m src.run_lab --drop-outliers` şübhəli yüksək məbləğləri çıxarır; `--outlier-limit 2000` həddi dəyişir. Bu əmrlər lokal nəticə fayllarını yeniləyir. Standart siyasəti bərpa etmək üçün `python -m src.run_lab` işlədin.

## Struktur
- `src/profile_data.py`: shape, info, isna, value_counts, sample, describe.
- `src/clean_customers.py`: dublikat, şəhər, telefon, email.
- `src/clean_orders.py`: status, məbləğ, tarix, outlier.
- `src/merge_data.py`: validate və indicator, müştərisiz sifarişlər.
- `src/clean_pandas.py`, `src/analytics.py`, `src/clean_polars.py`: pandas və Polars lazy pivot və analitika.
- `cleaning_log.csv`, `REPORT.md`, `DECISIONS.md`, `AI_USAGE.md`: tələb edilən sənədlər.
- `evidence/`, `screenshots/`: faktiki nəticələr, Polars explain planı, terminal jurnalı.

Xam data Git-ə əlavə edilmir; yalnız müəllimin generatoru, kod və sübutlar saxlanılır. Ölçmələr ChatGPT Linux icra mühitində aparılıb. Şəxsi kompüterdə təkrar icra və ekran görüntüləri tələb olunur.
