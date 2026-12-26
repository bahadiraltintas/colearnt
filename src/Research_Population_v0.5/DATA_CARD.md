# ORTA-001-v1.0.0 • Veri kartı

## Amaç

Bir simülasyon araştırmasının denklemlerini, içeriğini veya grup yapısını değiştirirken aynı kişilerin aynı koşullardan başlamasını sağlamak. Eğitim kademesi yalnızca ortaokuldur. Yetişkin eğitimi ve diğer okul kademeleri bu dosyada yoktur. Veri sadece sentezlenmiş profilleri içerir. Gerçek öğrencilere ait bireysel kayıtlar yoktur.

## Kaynak ve kapsam

Önceki v0.4 paketindeki 10.000 öğrencinin başlangıç çekilişleri ve sınıf bağları korunmuştur. Ana tabloda yalnız dokuz alan vardır. Eski sanal numara 1, S00001 olarak kodlanır. Sınıf ve öğretmen için benzer biçimde C001 ve T001 kullanılır. Birincil sürüm ORTA-001-v1.0.0 olup araç sürümü 0.5.0'dır. Ana CSV özeti aşağıdadır.

```
c25b36d7a29fa546d1521466ebf62ad43921e7648072bcb283094d6f4c85cbdf
```

Genel başlangıç göstergeleri ilk simülasyondaki varsayımlardan gelir. Bunların başka bir derste aynı davranışı öngöreceği gösterilmemiştir. Gerçek bir okul veya ülke örneklemine göre temsil gücü yoktur. Okul düzeyinde bağımsızlık kurgulanmamıştır. Öğretmen ve sınıf kodları küme ilişkilerini tanımlar. Öğretmen yeterliği, akran ilişkileri, yaş, cinsiyet veya sosyoekonomik durum bilgisi içermez.

## Sayısal tanım

- k0, Beta(2,6) dağılımından gelen ortak başlangıç bilgi indeksidir. Sınav sonucu değildir. Eşit kuramsal olasılıklı beş dilim, F(k) = 1−(1−k)^6(1+6k) değerini 0,2, 0,4, 0,6 ve 0,8 eşiklerinde bölerek üretildi. Alt grupta yeniden dilimleme yapılmaz.
- b, Beta(3,9) ve Beta(8,2) çekilişlerinin çarpımıdır. Önceki dinamikte iki bileşen tek başına ayırt edilemediği için yalnız çarpım tutulur.
- m0, Beta(7,3) dağılımından gelen başlangıç motivasyon değişkenidir. Anket puanı değildir.
- h_relative, başlangıç yarı ömrü için boyutsuz çarpandır. exp(0,55 Z) değerleri, b ile pozitif sıra ilişkisi yaratacak şekilde dizilmiştir. Z standart normaldir. b ile log(h_relative) arasında yaklaşık 0,338 korelasyon vardır. Bu kurulumdaki bağımlılık bir varsayımdır. Gerçek süre H = çalışmanın gün ölçeği × h_relative olarak elde edilir. Önceki matematik çalışmasının 14,58 günlük katsayısı ana profilin parçası değildir.

| Kuramsal başlangıç dilimi | Öğrenci | Pay |
|---|---:|---:|
| A1 | 1.928 | %19,28 |
| A2 | 1.968 | %19,68 |
| A3 | 2.020 | %20,20 |
| A4 | 1.960 | %19,60 |
| A5 | 2.124 | %21,24 |

## Araştırma tasarımı

**Aynı profilleri yeniden kullanma.** Başlangıç dosyası aynı tutulduğunda karşılaştırmalarda öğrenciler eşlidir. Aynı kimliği yeni ve bağımsız bir kişi olarak toplam örnekleme eklemeyin. Birden fazla yayında bu dosyanın yeniden kullanıldığını belirtin. Tekrarlar gerçek örneklem büyüklüğünü artırmaz.

**Çakışmayan araştırma grupları.** Birey düzeyinde dışlama, aynı öğretmenin başka öğrencilerini dışlamaz. Öğretmen düzeyinde dışlama bu sürümde öğrencileri ve sınıfları da ayırır. Ayrı gruplar aynı üretim varsayımlarını paylaşır. Bu yöntem bağımsız saha doğrulaması sağlamaz.

**Boylamsal araştırmalar.** Varsayılan yeniden kullanım her çalışmayı başlangıç durumundan başlatır. Öğrenmenin devam ettiği bir araştırmada önceki durum, zaman, model sürümü ve aktarım kuralı ayrı bir dosyada açıkça kaydedilmelidir. Program sonuçları kendiliğinden sonraki çalışmaya aktarmaz.

**Yeni ders veya teknik.** Konuya özgü ön bilgi, test güçlükleri, uygulama, öğrenme güncellemesi ve ölçüm modeli ilgili araştırmada tanımlanmalı. Gerekli değişkenler yoksa yeni bir ek tablo oluşturun. Aynı öğrenciyi yeniden kullanmak bir müdahalenin etkisini kanıtlamaz. Örneğin matematik katsayıları okuduğunu anlama deneyine kendiliğinden uygulanamaz.

**Örnekleme.** Seçim ve kol ataması tohum, aşama etiketi ve kimlik üzerinden ayrı SHA-256 sıralamalarıyla yapılır. Dilimli seçimde oranlara göre en büyük kalan yöntemi kullanılır. Rastgele sıralanan dilimlerdeki öğrenciler ortak bir kol sırasıyla dönüşümlü atanır. Dilim içinde ve toplamda kol sayıları en fazla bir kişi farklılaşır. Küme düzeyinde denge birim sayısı üzerinden kurulur. Küme ataması yapılan tasarımlarda analiz ve belirsizlik hesabı da buna göre yürütülmelidir.

## Sürüm ve paylaşım

1. Eski sürümün CSV'si ve kimlikleri korunur. Yeni deney veya yeni sonuç tablosu ana veriyi değiştirmez. Kod sürümü, ders modeli ve veri sürümü ayrı izlenir.
2. Kişi özelliklerini veya sınıf eşleşmelerini değiştiren bir revizyon yeni nüfus sürümü gerektirir. Yeni bir okul kademesi veya baştan üretilmiş bağımsız bir sentetik evren için farklı topluluk kodu kullanılmalıdır. Sürümler arası kimlik eşleşmesi varsayılmamalıdır.
3. Her araştırma için kullanılan CSV özeti, dahil etme ve dışlama listeleri, kod sürümü, atama birimi ve tohum, müdahale, çıktı ölçütü ve parametrizasyon raporlanmalı. Veri ve kod paylaşım lisansı veya DOI belirlenmedi. Paket özel çalışma alanına kaydedildi, herkese açık yayımlanmadı.

## Makale yöntem bölümü için uyarlanabilir metin

Araştırmanın başlangıç profilleri ORTA-001-v1.0.0 adlı 10.000 kişilik sentetik ortaokul topluluğundan alındı. Her profil için öğrenci kodu, sınıf ve öğretmen bağlantıları, başlangıç bilgi göstergesi ve dilimi, bileşik öğrenme katsayısı, başlangıç motivasyonu ve göreli yarı ömür çarpanı sabit tutuldu. Konuya özgü özellikler, grup atamaları ve sonuçlar ayrı tablolarda saklandı. Profillerin eğitim düzeyiyle ilişkili özellikleri varsayımsal olarak üretildiğinden bulguların kapsamı tanımlanan simülasyon koşullarıyla sınırlıdır.

Bu metne araştırmaya özgü örneklem sayısını, atama birimini, kullanılan modeli ve varsa önceki çalışmalarla örtüşen kişi sayısını ekleyin. Arşiv, tasarım ve uygulama verilerinin yerini tutmaz.
