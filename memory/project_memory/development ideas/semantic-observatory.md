# Semantic Observatory geliştirme fikirleri

28 Kasım 2026 · Daha sonra değerlendirmek üzere

## Kaydedilen analizleri sürümleme

Observatory'nin ürettiği `role-analysis.json` dosyasına şema sürümü ve analizde kullanılan ayarlar ile rol kurallarını tanımlayan bilgiler ekle. Böylece arayüz eski dosyaları açabilir ve aynı kaynak koddan üretilen iki analizin neden farklı olduğu anlaşılabilir. Eski analiz ve sahne dosyalarının açılmasını doğrula.

## Ajan yorumlarını kaynak koda bağlama

Ajanın bir fonksiyona verdiği rolün dayanağına kaynak dosyası ve satır aralığı ekle. İlk adımda bu referansı kartta göster. Kaynak metin arayüze sağlandığında ilgili satırları Observatory içinde aç. Dosyayı doğrudan editörde açma seçeneği daha sonra değerlendirilebilir.
