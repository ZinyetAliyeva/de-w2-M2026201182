"""Customer keys, city and telephone normalization, optional missing email."""
import unicodedata
from src.rules import CITY

def deduplicate(frame, name, key, stats, log):
    before=len(frame)
    cleaned=frame.drop_duplicates().copy()
    if cleaned[key].duplicated().any():
        raise ValueError(f"Conflicting {key}; manual resolution needed")
    stats[name+"_duplicates"]=before-len(cleaned)
    log(name+"_exact_duplicates",before,len(cleaned),before-len(cleaned),"Təkrarlanan eyni sətrin bir nüsxəsini saxla.")
    return cleaned

def clean_customers(customers, stats, log):
    before=len(customers)
    city = customers.city.map(lambda x: unicodedata.normalize("NFC", x).strip().casefold()).map(CITY)
    if city.isna().any(): raise ValueError("Unknown city")
    stats["city_normalized"]=int((customers.city!=city).sum())
    customers["city"]=city
    log("city_normalization",before,before,stats["city_normalized"],"Şəhər yazılışlarını vahid ada çevir.")
    phone=customers.phone.str.replace(r"\D","",regex=True).str.replace(r"^(994|0)","",regex=True)
    if not phone.str.fullmatch(r"\d{9}").all(): raise ValueError("Invalid phone length")
    canonical="+994"+phone
    stats["phone_normalized"]=int((customers.phone!=canonical).sum())
    customers["phone"]=canonical
    log("phone_normalization",before,before,stats["phone_normalized"],"Telefonu +994 və 9 rəqəm formatına sal.")
    stats["missing_email"]=int(customers.email.isna().sum())
    log("missing_email_retained",before,before,stats["missing_email"],"Email analitika üçün vacib deyil; olmayan ünvan uydurulmur.")
    stats["unique_customers"]=len(customers)
    return customers
