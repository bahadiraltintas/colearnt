# ORTA-001 • Araştırmalarda yeniden kullanılabilir öğrenci topluluğu

**Veri sürümü 1.0.0 · Yazılım 0.5.0 · 26 Aralık 2026**

ORTA-001 aynı 10.000 sentetik ortaokul öğrencisinin farklı araştırmalarda sabit başlangıç profilleriyle kullanılmasını sağlar. Önceki araştırmanın matematik konuları ve sonuçları yeni çalışmaya kendiliğinden geçmez. Topluluk bir Türkiye örneklemi, ölçülmüş öğrenci normu ya da doğrulanmış psikometrik ölçek sunmaz.

## Üç kullanım yolu

1. **Kod yazmadan seçim** için Population_Catalog_v1.0.0.html dosyasını tarayıcıda açın. Öğrenci, sınıf, öğretmen ve başlangıç bilgi dilimini filtreleyin. Seçimi indir düğmesi filtreyle eşleşen tüm sayfaları CSV olarak verir. Bu seçim ölçüte dayalıdır. Rastgele grup ataması için aşağıdaki araçları kullanın.
2. **Başka bir analiz programında** data/Reference_Student_Population_v1.0.0.csv dosyasını açın. Ayraç virgül, ondalık işareti nokta, kodlama UTF-8. İlk beş sütunu metin olarak alın. Ana dosyanın üzerine kaydetmeyin. Her yeni çalışmanın ölçümlerini farklı bir tabloda tutun.
3. **Tekrarlanabilir örnekleme** için klasörde komut satırını açın. Aşağıdaki işlemler yalnız Python standart kütüphanesini gerektirir. Windows'ta python3 yerine py kullanılabilir.

```bash
python3 population.py kontrol
python3 population.py yeni deney01 --ad deney01 --tohum 71 --sayi 500 --dilimli --gruplar kontrol uygulama
python3 population.py yeni deney02 --ad deney02 --tohum 72 --dahil deney01/baseline.csv --dilimli --gruplar A B
python3 population.py yeni deney03 --ad deney03 --tohum 73 --haric deney01/assignment.csv --sayi 500
python3 population.py tekrar deney01 tekrar01
```

İlk komut ana veriyi denetler. İlk deney beş dilimin payını yaklaşık koruyarak 500 öğrenci seçer ve iki kola ayırır. İkinci deney aynı 500 öğrenciyi başlangıca döndürüp yeni atama yapar. Üçüncü deney bu kişilerin dışından 500 öğrenci seçer. Öğrenciler çakışmasa bile sınıflar ortak olabilir. Son komut eski çalışma planını yeni bir klasörde, sonuçların taşınmadığı haliyle tekrar kurar.

## Hazır üç örnek

| Çalışma | Öğrenci | Atama | Diğer çalışmalarla ilişkisi |
|---|---:|---|---|
| examples/A_matematik | 500 | 10 öğretmen, 20 sınıf, 2 kol | Referans grup |
| examples/B_okuma | 500 | Öğrenci, başlangıç dilimleri dengeli, 2 kol | A ile birebir aynı başlangıç tablosu |
| examples/C_yeni_grup | 500 | 10 başka öğretmen, 20 başka sınıf, 2 kol | A ve B ile ortak öğrenci, sınıf veya öğretmen yok |

Bu örnekler araştırma düzenini gösterir. Müdahale etkisi veya okuma başarısı üretilmedi. Her kolda 250 kişi bulunması bir güç analizi sonucu değildir. Örnekleri yeniden kurmak için python3 examples.py komutu new_examples dizinini üretir.

Küme düzeyinde tam gruplar seçmek için örnek komutlar aşağıdadır.

```bash
python3 population.py yeni sinif_deneyi --ad sinif01 --tohum 101 --birim class_id --sayi 20
python3 population.py yeni ogretmen_deneyi --ad ogretmen01 --tohum 202 --birim teacher_id --sayi 10 --haric sinif_deneyi/assignment.csv
```

Birim öğrenci, sınıf veya öğretmen olabilir. --sayi seçilecek birim sayısıdır. Bir öğretmenin iki sınıfı ve 50 öğrencisi vardır. --haric seçilen birime göre çalışır. Öğretmen düzeyinde dışlanan bir öğrenci, o öğretmenin iki sınıfının da seçim dışında kalmasını sağlar. --dilimli yalnızca öğrenci biriminde kullanılabilir. Kümeli ve eksik bir seçim, tam sınıf ya da tam öğretmen grupları istenen çalışmaya sokulmaz.

## Her çalışmadaki bağımsız dosyalar

- baseline.csv seçilmiş öğrencilerin sabit profillerini içerir.
- assignment.csv çalışma kimliğini, atama birimini ve kolu içerir.
- outcome_template.csv sonuç için boş alanlar içerir. Kopyasını sonuc.csv adıyla kaydedin. Birden çok ölçüm için öğrenci başına ek satırlar oluşturun. outcome ölçütün adını, time ölçüm zamanını, value değerini belirtir. Birimleri çalışmanın veri sözlüğünde tanımlayın. Boş hücreye otomatik sıfır vermeyin.
- study.json örnekleme tohumu, kullanılan sürümler, dosya özetleri ve grup sayılarını kaydeder. include.csv ve exclude.csv yalnız gerektiğinde oluşturulur. Bunlar önceki ölçümleri taşımaz.
- Her çalışmaya benzersiz çalışma kodu verin. Profil anahtarı population_id + student_id, sonuç anahtarı bunlara ek olarak study_id + outcome + time alanlarından oluşur. Aynı kişinin farklı denemelerini de kaydediyorsanız deneme kodu ekleyin.

## Python içinde kullanım

```python
from topluluk import load, select, attach
from orneklem import plan

nufus = load()
kollar = plan(nufus, seed=310, n_units=600, arms=("A", "B", "C"), stratify="band")
kisiler = select("examples/B_reading/baseline.csv")
atamali = attach(kisiler, "examples/B_reading/assignment.csv", prefix="okuma")
print(len(nufus), len(kollar), atamali[0]["student_id"], atamali[0]["okuma__arm"])
```

load() salt okunur kayıtlar döndürür. select() öğrenci kümesini ana veriden geri yükler. attach() her öğrenci için bir satır içeren bir dosyayı anahtar üzerinden ekler. Ek sütunlar metindir, alan adı başına çalışma öneki eklenir. Tablo yeniden sıralanabilir. Sürüm, kapsam veya kimlikler tutmazsa işlem durur. Birden çok ölçümlü veriyi ayrıca uzun biçimde saklayın.

## Denetim ve izlenebilirlik

```bash
python3 -B validate.py
python3 -m pip install -r requirements.txt
python3 -B validate.py --tam
```

İlk komut paket özetlerini ve 16 testi denetler. NumPy yalnız eski simülasyonu ve ilk üretimi yeniden hesaplamak için gereklidir. Tam denetim arşivdeki örneği, 25 puan hücresini ve nüfus dosyalarını yeniden kurar. Referans ortam Python 3.12.16 ve NumPy 2.3.5. Farklı platformlarda son basamaklar değişebilir. Makalelerde aynı nüfus kullanılacaksa dağıtılan CSV ve SHA-256 özeti esas alınmalıdır.

Üretici yalnızca boş veya yeni klasöre yazar. Örnekleme yapmak için üreticiyi farklı öğrenci sayısıyla yeniden çalıştırmayın. Değişen çekim boyu aynı tohumda bile önceki kimliklerin başka özelliklere bağlanmasına yol açabilir.

## Paket rehberi

- DATA_CARD.md araştırma varsayımlarını, sürüm kurallarını ve makale yöntem metnini içerir. data_dictionary.csv alanları tanımlar.
- data/manifest.json nüfus sürümünü, üretim tohumunu ve dosya özetlerini saklar. data/matematik04 yalnız v0.4 matematik çalışmasının ek verileridir.
- population.py ve sampling.py yeni çalışmalar içindir. catalog.py çevrimdışı görünümü üretir.
- generate.py, compatibility04.py ve archive04/ eski hesaplarla uyumluluk içindir. archive04/target.json eski 25 hücrenin beklentilerini saklar. Eski sonuçlar seçim veya yeni deney girdisi olarak okunmaz.
