# Həftə 2 — Fərdi tapşırıq hesabatı
**Zinyət Əliyeva — M2026201182 — M656a4**

Müəllimin dəyişdirilməmiş `gen_w2.py` generatoru 2026201182 ilə işlədildi. Python 3.12.16, pandas 2.2.3, Polars 1.36.1; ölçmə ChatGPT Linux icra mühitində aparılıb (şəxsi kompüterdə deyil).

## 1. Tanıma və altı keyfiyyət ölçüsü
Xam sifarişlər: 61 518 × 5; müştərilər: 2 204 × 4. İlk şübhələr: 166 boş məbləğ, 336 eyni sifariş dublikatı, 15 326 fərqli kapitalizasiyalı status və müxtəlif şəhər adları. [Faktiki shape/info/isna/value_counts və sample çıxışı](screenshots/terminal-log.txt).

| Ölçü | Xam datada müşahidə və yoxlama |
|---|---|
| Tamlıq | 166 boş amount; 101 boş email (dublikatlar daxil). |
| Unikallıq | 336 sifariş, 22 müştəri eyni dublikatıdır; ziddiyyətli ID yoxdur. |
| Düzgünlük | 305 mənfi amount; rəqəm və tarix parse yoxlaması. |
| Ardıcıllıq | 15 326 status Completed yazılıb; 11 şəhər yazılışı 4 ada gətirildi. |
| Vaxtında olma | 119 tarix 2026 analiz dövründən kənardır (2027); dublikat daxil. |
| Dəqiqlik | 132 xam amount >1000 AZN; xarici satış sübutu yoxdur, buna görə yalnız şübhəli qeyd edilir. |

## 2. Təmizləmə və birləşdirmə
61 518 → 59 786 sifariş (1 732 çıxarıldı): 336 dublikat, 166 boş məbləğ, 302 mənfi, 0 parse-edilməyən tarix, 116 2027 tarixi, 812 müştərisiz sifariş. Müştəri cədvəli 2 204 → 2 182 unikal müştəri; 1 317 şəhər yazılışı və 2 182 telefon standartlaşdırıldı, 100 boş email saxlandı. 15 249 status düzəldildi. `merge(validate="many_to_one", indicator=True)` 812 uyğunlaşmamış sifariş (152 315.77 AZN) aşkar etdi, şəhər məlumatı uydurulmadan çıxarıldı. [Addım-addım jurnal](cleaning_log.csv).

**Outlier:** 128 sifariş >1000 AZN işarələndi; müəllimin generatorunda kəskin artırılmış dəyərlər var, amma konkret yanlış satışlar ayrıca etiketlənmir. Onları avtomatik silmədim. Son tamamlanmış sifarişlərdə 57 belə məbləğ 1 179 285.00 AZN təşkil edir. Bunları çıxarmaq gəliri 2 546 879.49 AZN-dən 1 367 594.49 AZN-ə endirərdi; nəticə anomal dəyərlərə həssasdır.

## 3. Analitik cədvəllər
29 915 tamamlanmış sifarişin 4 şəhər × 12 ay üzrə cəmi 2 546 879.49 AZN. [48 hüceyrəlik pivot (qəpik)](evidence/city_month_cents.csv).
- 2 182 müştərinin ilk iki təmiz, uyğunlaşdırılmış sifarişi arasındakı median 8 gündür (statusdan asılı olmayaraq; tarix/order_id ardıcıllığı).
- Ən gəlirli ay: may 2026 — 323 870.51 AZN.
- Ən gəlirli şəhər: Bakı — 794 432.42 AZN.
- Ən yüksək şəhər-ay hüceyrəsi: Gəncə, dekabr — 112 732.91 AZN.
- Müştəri dublikatlarını silmədən join etsəydik, eyni tamamlanmış sifarişlərin təkrar sayılması gəliri 16 041.31 AZN şişirdərdi.

## 4. pandas və Polars lazy benchmark
Hər mühərrik üçün 3 real ölçmə (fayl oxuma + təmizləmə + join + pivot), eyni qəpik nəticələri. pandas eager jurnalı da hesablayır, Polars analitik planı yalnız lazım olan sütunlara proyeksiya edir; buna görə bu tam eyni daxili işin benchmarkı deyil, praktik pipeline müqayisəsidir.

| Üsul | 1-ci (s) | 2-ci (s) | 3-cü (s) | Orta (s) |
|---|---:|---:|---:|---:|
| pandas | 0.2541 | 0.2376 | 0.2475 | 0.2464 |
| Polars lazy | 0.0609 | 0.0372 | 0.0329 | 0.0436 |

Bu mühitdə Polars təxminən 5.64 dəfə sürətlidir. Bütün 48 hüceyrə üç ölçmədə eynidir. `explain(optimized=True)` çıxışında CSV SCAN → SELECTION → UNIQUE → INNER JOIN → AGGREGATE → SORT görünür; [tam plan](evidence/polars_plan.txt). Vaxtlar avadanlıq və keşdən asılıdır.

## 5. Yoxladığım məsləhətlər
`sample(15, random_state=1)` təsadüfi sətirlərdə 2027 tarixini və BAKU/GANJA yazılışlarını göstərdi; `describe(include="all")` 167 420 AZN maksimumunu üzə çıxardı. NFC yoxlamasında 0 dəyişiklik görüldü. `explain` lazy filtrlərin CSV scan-a itələndiyini göstərdi. [Ölçmələrin JSON sübutu](evidence/metrics.json).
