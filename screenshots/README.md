# Ekran sübutu

`terminal-log.txt` faktiki Linux terminal çıxışıdır: ID, whoami, date, versiyalar, profil, təmizləmə və üç ölçmə nəticələri. Bu, tələbənin öz kompüterindən çəkilmiş ekran görüntüsü deyil.

Şəxsi kompüterdə aşağıdakı əmrləri işə salın; hər ekran görüntüsündə ID, whoami və tarix görünsün:

```powershell
Write-Output "M2026201182"
whoami
Get-Date
python gen_w2.py 2026201182
python -m src.run_lab
```

Linux/macOS-da `date` istifadə edin. Şəkilləri bu qovluğa əlavə edin. Xam data fayllarını yükləməyin.
