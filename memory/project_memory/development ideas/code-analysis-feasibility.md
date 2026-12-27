# Kod analizi ve görselleştirme fizibilitesi

26 Aralık 2026 · Tasarım kararı ve ilk efor tahminleri

## Mimari karar

Ortak Graph modelini ve özelleşmiş alt şemaları doğrudan uygulayacağız.
Üreticiler kendi grafik türlerinin şemasına uygun çıktı verecek. Viewer ve
diğer araçlar aynı çıktıyı okuyacak. Eski formatlar için adaptör yazılmayacak.

İlk uçtan uca deneme **Graph → Code Graph → Call Graph** olacak.
Graph Registry, `graph_type` ve `schema_version` üzerinden şemayı ve
görselleştirme profilini seçecek. İlk kabul testi, Call Graph aracının örnek
çıktısının şema doğrulamasından geçmesi ve Viewer'da aynı düğüm kimlikleri
ve çağrı ilişkileriyle açılmasıdır.

Uyumsuz değişikliklerde yeni sözleşme sürümü yayımlanacak. Sürüm notlarında
değişen alanlar, desteklenen sürümler ve eski çıktıların kaynaktan nasıl
yeniden üretileceği açıklanacak. Viewer desteklemediği sürümü açıkça bildirecek.

## Aktif yol haritası

1. **Tamamlandı.** Griffe entegrasyonu, Semantic Cards zenginleştirmesi ve Observatory kartlarında gösterim.
2. **Sıradaki aşama.** Ortak sembol kimliği ve Code Symbol Index.
3. Graph şemaları, Registry ve Viewer entegrasyonu.
4. Dosyalar arası çağrılar, bağımlılıklar ve tip ilişkileri.
5. Grafikler arası gezinme, kaynak kod erişimi ve artımlı indeksleme.
6. Dosyalar arası veri akışı ve ileri tip analizi.

## İlk fizibilite değerlendirmesi

Tahminler tek geliştirici için testler dahil ilk kullanılabilir sürümü kapsar.
İlk değerlendirmede Viewer entegrasyonu için adaptör seçeneği düşünülmüştü.
Aşağıdaki ilk tahminler karşılaştırma için korunmuştur. Üretici ve Viewer
değişikliklerinin eforu ilk uçtan uca denemeden sonra yeniden değerlendirilmeli.

| Kabiliyet | Fizibilite | Zorluk | Tahmini efor (geliştirici-gün) |
|---|---|---|---|
| Griffe ile dokümantasyon çıkarma | Çok yüksek | Düşük | 1–2 |
| Semantic Cards zenginleştirme | Çok yüksek | Düşük | 1–2 |
| Shared Symbol Identity | Yüksek | Orta | 2–3 |
| Graph Schema ve Registry | Yüksek | Orta | 2–4 |
| Call Graph Viewer entegrasyonu | Yüksek | Orta | 2–3 |
| Code Symbol Index | Yüksek | Orta | 3–5 |
| Multi-file Call Graph | Yüksek | Orta-yüksek | 5–10 |
| Object & Type Graph | Yüksek | Orta-yüksek | 4–7 |
| Cross-Graph Navigation | Yüksek | Orta | 3–5 |
| Incremental Indexing | Yüksek | Yüksek | 5–10 |
| Cross-file Data Flow | Kısmi | Çok yüksek | 15–30+ |

## Teknik dayanaklar

- [Griffe deneyinde](griffe-integration.md) Google biçimindeki örnek docstring ayrıştırıldı. Tipler için Semantic AST anotasyonları da gerekli.
- [Ortak sembol kimliği](code-symbol-index-and-multi-file-analysis.md) grafikler arası geçişin ön koşulu. CFG ve DFG düğümleri ait oldukları fonksiyona bağlanabilir.
- [Grafik mimarisinde](code-analysis-and-visualization.md) en erken sınanması gereken konu, mevcut Viewer'ın pozitif tam sayı kimlikleriyle sınırlı olması.
- [Observatory iyileştirmeleri](semantic-observatory.md) içindeki analiz dosyası sürümleme ve ajan yorumlarını satırlara bağlama önerileri ertelendi. Dosyalar arası veri akışı ise ayrı analiz ve doğrulama gerektirir.
