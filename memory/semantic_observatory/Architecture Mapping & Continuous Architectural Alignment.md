# Architecture Mapping & Continuous Architectural Alignment

## 1. Amaç

Üst düzey kavramsal mimari ile alt düzey kaynak kodu arasında açık, kalıcı, çift yönlü ve doğrulanabilir ilişkiler kurmak.

Bu yaklaşım, **Continuity Across Abstraction** ilkesinin teknik olarak gerçekleştirilmesini amaçlar. İnsan, sistemin yüksek seviyedeki kavramsal bütünlerinden başlayarak soyutlama seviyeleri arasında ilerleyebilmeli ve doğrudan ilgili kaynak koduna ulaşabilmelidir.

Aynı zamanda kaynak kodundan hareketle sistemin kavramsal mimarisine ulaşmak ve yeni ortaya çıkan mimari yapıları tanımak da mümkün olmalıdır.

## 2. Semantik ve Yapısal İlişkilerin Ayrımı

Mimari ile kaynak kodu arasındaki ilişkiler iki farklı kategoride ele alınabilir:

- **Semantic Relation:** Bir kaynak kodunun neyi temsil ettiğinin, hangi amaca hizmet ettiğinin ve mimari içerisindeki rolünün anlaşılması.
- **Structural Relation:** Bir mimari bileşenin hangi modüller, sınıflar, fonksiyonlar ve diğer kaynak kodu unsurları ile gerçekleştirildiğinin belirlenmesi.

Semantik ilişkilerin keşfi AI inference gerektirebilir. Yapısal ilişkiler ise açık eşleştirmeler üzerinden deterministik olarak kurulabilir ve denetlenebilir.

Bu iki ilişki türü birbirinin alternatifi değil, tamamlayıcısıdır.

## 3. Architecture Mapping

Her mimari çekirdeğe kalıcı bir kimlik (ID) verilir. Bu kimlik, ilgili kaynak kodu unsurları ve doğrulama mekanizmaları ile ilişkilendirilir.

Örnek bir mimari model:

```yaml
id: inventory.lot_sizing
name: Lot Sizing
purpose: Determine suitable or optimal order quantities

implementation:
  - module: inventory.planning.lot_sizing
    symbol: WagnerWhitin

  - module: inventory.planning.lot_sizing
    symbol: SilverMeal

validation:
  - tests/test_lot_sizing.py
```

AST (Abstract Syntax Tree) ve diğer kaynak kodu analiz mekanizmaları kullanılarak belirtilen modüllerin, sınıfların ve fonksiyonların mevcut olup olmadığı deterministik olarak denetlenebilir.

Böylece mimari model, yalnızca bir dokümantasyon olmaktan çıkar ve kaynak koduyla doğrulanabilir ilişkileri olan bir model haline gelir.

Kalıcı kimlikler, mümkün olduğunca mimari bileşenlerin değişebilir isimlerinden ve dosya konumlarından bağımsız tutulmalıdır.

### 3.1. Kavramsal Mimari ve Fiziksel Dosya Yapısı

Kavramsal mimari ağacı ile fiziksel dosya ağacı birbirinden ayırt edilmelidir.

Kavramsal mimari, sistemin kimliğini, amaçlarını, bütünlerini ve bunların arasındaki ilişkileri temsil ederken fiziksel dosya yapısı, bu mimarinin teknik realizasyonunu temsil eder.

İki yapının aynı hiyerarşiye sahip olması gerekmez.

Bir mimari çekirdek birden fazla kaynak kodu unsuruyla gerçekleştirilebilir. Aynı kaynak kodu unsuru da birden fazla mimari çekirdekle farklı ilişkiler içerisinde bulunabilir.

Dolayısıyla eşleştirme mekanizması yalnızca bire bir değil, çoktan çoğa (many-to-many) ilişkileri de desteklemelidir.

## 4. Architecture Mapping Layer

Architecture Mapping Layer, üç farklı modeli birbirine bağlayan bir teknik katman olarak düşünülebilir.

| Model              | Temsil ettiği alan                                                           |
| ------------------ | ---------------------------------------------------------------------------- |
| Architecture Graph | Sistemin kavramsal mimarisi, çekirdekleri, amaçları, sınırları ve ilişkileri |
| Code Graph         | Kaynak kodunun yapısal gerçekliği, modülleri, sembolleri ve bağımlılıkları   |
| Semantic Graph     | Kaynak kodunun anlamı, rolleri, amaçları ve semantik ilişkileri              |

Architecture Mapping Layer, bu modeller arasındaki ilişkilerin saklanmasını, izlenmesini, denetlenmesini ve yeniden değerlendirilmesini sağlar.

```text
       Architecture Graph
              ↕
    Architecture Mapping Layer
          ↙       ↘
    Code Graph   Semantic Graph
```

Bu katman belirli bir uygulama alanına, programlama diline veya kullanıcı arayüzü teknolojisine bağımlı olmak zorunda değildir.

## 5. Çift Yönlü Süreklilik

### 5.1. Top-down — Realization

Kavramsal mimariden kaynak koduna doğru ilerleme.

- Mimari çekirdeklerin geliştirilmesi.
- Alt çekirdeklerin ve sözleşmelerin belirlenmesi.
- İlgili kaynak kodlarının oluşturulması veya değiştirilmesi.
- Mimari amaçların teknik olarak gerçekleştirilmesi.
- Gerçekleştirilen yapıların doğrulanması.

### 5.2. Bottom-up — Recognition

Kaynak kodundan kavramsal mimariye doğru ilerleme.

- Kaynak kodunun yapısal ve semantik analizi.
- Kodun mevcut mimari içerisindeki yerinin tanınması.
- Henüz eşleştirilmemiş ilişkilerin keşfedilmesi.
- Yeni ortaya çıkan mimari çekirdeklerin tanınması.
- Gerektiğinde kavramsal mimarinin yeniden değerlendirilmesi.

Mimari yalnızca kaynak kodunu şekillendiren bir yapı değildir. Kaynak kodunun gelişimi de mimarinin yeniden anlaşılmasına ve gelişmesine vesile olabilir.

## 6. Recognition, Confirmation, Binding & Validation

Tanımak (Recognition) ile tanımlamak (Definition) arasındaki ayrım, mimari eşleştirme mekanizmasının temel ilkelerinden biridir.

Semantik olarak keşfedilen bir ilişki, değerlendirildikten sonra açık ve kalıcı bir yapısal bağlantıya dönüştürülebilir.

### Recognition

AI, kaynak kodu ile kavramsal mimari arasındaki semantik ilişkiyi keşfeder veya tanır.

### Confirmation

İnsan, keşfedilen ilişkiyi değerlendirir ve gerektiğinde onaylar, düzeltir veya reddeder.

### Binding

Onaylanan ilişki, açık ve kalıcı bir eşleştirme olarak kaydedilir.

### Continuous Validation

Kaynak kodu ve mimari değiştikçe kaydedilen ilişkinin yapısal geçerliliği denetlenir.

```text
Recognition
     ↓
Confirmation
     ↓
Binding
     ↓
Continuous Validation
     ↕
Re-evaluation
```

Böylece AI'ın her seferinde aynı semantik çıkarımı yeniden yapmasına ihtiyaç kalmaz. Fakat gerektiğinde ilişki yeniden değerlendirilebilir.

Bu mekanizma, semantik keşfin esnekliği ile deterministik eşleştirmenin güvenilirliğini bir araya getirir.

## 7. Deterministik Analiz ve AI Inference

| İşlem                                       | Yöntem                        |
| ------------------------------------------- | ----------------------------- |
| Mimari kimliklerin eşleştirilmesi           | Deterministik                 |
| Fonksiyon ve sınıfların tespiti             | Deterministik                 |
| Statik olarak çözülebilen import ilişkileri | Deterministik                 |
| Statik olarak çözülebilen çağrı ilişkileri  | Deterministik                 |
| Mimari sınırların denetlenmesi              | Kural temelli                 |
| Sözleşmelerin doğrulanması                  | Tests / Formal Verification   |
| Kodun amacının anlaşılması                  | AI Inference                  |
| Semantik rollerin tanınması                 | AI Inference                  |
| Yeni mimari çekirdeklerin keşfi             | AI Inference                  |
| Semantik uyumun değerlendirilmesi           | AI Inference / Human Judgment |

Deterministik mekanizmalar, açıkça ifade edilebilen ve yapısal olarak denetlenebilen ilişkiler için kullanılmalıdır.

AI inference ise anlamın tanınması, yorumlanması ve yeni ilişkilerin keşfedilmesi için kullanılmalıdır.

Bir kaynak kodunun belirli bir mimari çekirdekle eşleştirilmiş olması, o çekirdeğin amacını doğru şekilde gerçekleştirdiğini tek başına kanıtlamaz.

Ayrıca dinamik çağrılar ve çalışma zamanında ortaya çıkan ilişkiler, statik analiz ile her zaman tespit edilemez.

## 8. Architecture Drift Detection

Architecture Mapping Layer'ın temel işlevlerinden biri, kavramsal mimari ile kaynak kodu arasındaki uyuşmazlıkların tespit edilmesidir.

Mimari model, sistemin amaçlanan veya tanınmış yapısını temsil ederken kaynak kodu sistemin mevcut teknik gerçekliğini temsil eder.

Bu iki temsil arasındaki ilişkiler sürekli olarak denetlenebilir.

### 8.1. Uyuşmazlık Türleri

| Uyuşmazlık              | Açıklama                                                                               |
| ----------------------- | -------------------------------------------------------------------------------------- |
| Missing Implementation  | Mimaride tanımlanmış fakat henüz kaynak kodunda gerçekleştirilmemiş bileşen.           |
| Unmapped Implementation | Kaynak kodunda bulunan fakat mimari karşılığı belirlenmemiş bileşen.                   |
| Broken Mapping          | Silinmiş, taşınmış veya değiştirilmiş bir kaynak koduna işaret eden geçersiz bağlantı. |
| Boundary Violation      | Bir bileşenin belirlenmiş mimari sınırlarını ihlal eden bağımlılık veya ilişki.        |
| Contract Violation      | Tanımlanmış sözleşmeye uymayan implementasyon.                                         |
| Semantic Drift          | Kaynak kodunun başlangıçtaki mimari amacından uzaklaşması.                             |

İlk beş uyuşmazlık türü, yeterince açık eşleştirmeler, kapsam kuralları ve doğrulanabilir sözleşmeler bulunduğunda büyük ölçüde deterministik olarak denetlenebilir.

Semantic Drift ise daha ziyade semantik değerlendirme gerektirir.

## 9. Implementation Drift & Architectural Emergence

Her mimari uyuşmazlık bir hata değildir.

Kaynak kodunun geliştirilmesi sırasında, önceden öngörülmemiş yeni bir mimari çekirdek ortaya çıkmış olabilir.

Bir uyuşmazlık tespit edildiğinde en az iki ihtimal değerlendirilmelidir.

### Implementation Drift

Kaynak kodu mimari amaçtan veya belirlenmiş sınırlardan uzaklaşmıştır.

Bu durumda kaynak kodunun yeniden düzenlenmesi gerekebilir.

### Architectural Emergence

Kaynak kodunda yeni bir mimari bütün veya ilişki ortaya çıkmıştır.

Bu durumda kavramsal mimarinin yeniden değerlendirilmesi ve geliştirilmesi gerekebilir.

```text
        Architecture Drift Detected
                     |
          ┌──────────┴──────────┐
          ↓                     ↓
 Implementation Drift   Architectural Emergence
          ↓                     ↓
 Review Implementation   Review Architecture
          └──────────┬──────────┘
                     ↓
         Architectural Alignment
```

Bu ayrım, Fractal Architecture'ın aşağıdan yukarıya ve yukarıdan aşağıya büyüme anlayışıyla doğrudan ilişkilidir.

Mimari, mutlak ve değişmez bir referans olarak kabul edilmemelidir. Mimari de kaynak koduyla birlikte gelişebilir.

Ayrıca henüz tamamlanmamış implementasyonlar, yardımcı fonksiyonlar ve bilinçli olarak ertelenmiş eşleştirmeler doğrudan mimari ihlal olarak değerlendirilmemelidir.

Uyuşmazlığın tespit edilmesi ile uyuşmazlık hakkında hüküm verilmesi birbirinden ayrılmalıdır.

## 10. Continuous Architecture Validation

Mimari doğrulama mekanizması, yazılım geliştirme sürecinin sürekli bir parçası haline getirilebilir.

Git ve CI süreçleriyle entegre edilerek her kaynak kodu veya mimari model değişikliğinde ilgili ilişkiler yeniden denetlenebilir.

Örnek bir Architecture Validator çıktısı:

```text
Architecture Validation
─────────────────────────────────────────────
Architecture references     48/48 resolved
Module boundaries           All respected
Declared contracts          12/12 passed
Unmapped symbols            2 detected
Semantic consistency        Review recommended

Potential architectural emergence:
  inventory.forecasting.ForecastEngine

Status: Review required
```

Bu mekanizma özellikle AI destekli programlamada önemlidir.

AI tarafından gerçekleştirilen değişikliklerin yalnızca teknik olarak çalışıp çalışmadığı değil, mimari bütünlük üzerindeki etkileri de değerlendirilebilir.

İnsan, her kaynak kodu satırını takip etmek zorunda kalmadan sistemin mimari gelişimini gözetebilir.

Ancak yapısal doğrulama, sistemin semantik veya işlevsel doğruluğunun tek başına garantisi değildir.

## 11. Continuous Architectural Alignment

**Continuous Architectural Alignment — Sürekli Mimari Uyum**

Kavramsal mimari ile kaynak kodu arasındaki ilişkilerin sürekli olarak görünür, izlenebilir, denetlenebilir ve yeniden değerlendirilebilir tutulmasını ifade eden bir tasarım ve geliştirme ilkesidir.

Amacı mimari ile kaynak kodunu zorla birbirine uydurmak değil, aralarındaki ilişkinin bilinçli bir şekilde gözetilmesini sağlamaktır.

Bu ilke şu esaslara dayanır:

- Kavramsal mimari ile teknik realizasyon birbirinden ayrılır, fakat birbirinden koparılmaz.
- Semantik olarak keşfedilen ilişkiler açık ve kalıcı bağlantılara dönüştürülebilir.
- Deterministik olarak denetlenebilen ilişkiler için tekrar tekrar AI inference yapılması gerekmez.
- Mimari uyuşmazlıklar sürekli olarak tespit edilebilir.
- Uyuşmazlıklar otomatik olarak hata kabul edilmez.
- Mimari ve kaynak kodu karşılıklı olarak gelişebilir.
- Semantik ilişkiler ve mimari kararlar yeniden değerlendirilmeye açık tutulur.
- İnsan, sistemin mimari bütünlüğünü ve gelişimini gözetmeye devam eder.

## 12. Code Writing Workbench ile İlişkisi

Architecture Mapping Layer, Code Writing Workbench'in temel teknik katmanlarından biri olabilir.

Workbench içerisinde insan, kavramsal mimari ağacındaki herhangi bir çekirdeği seçerek aşağıdaki unsurlara ulaşabilir:

- Çekirdeğin kimliği, amacı ve sınırları.
- Alt çekirdekleri ve diğer çekirdeklerle ilişkileri.
- İlgili modüller, sınıflar ve fonksiyonlar.
- Sözleşmeler ve doğrulama mekanizmaları.
- Kaynak kodu ve semantik roller.
- Tespit edilmiş mimari uyuşmazlıklar.
- Potansiyel yeni mimari çekirdekler.

Aynı şekilde herhangi bir kaynak kodu unsurundan hareketle onun ilişkili olduğu mimari bütünlere ulaşılabilir.

Böylece Progressive Disclosure, yalnızca bir kullanıcı arayüzü ilkesi olmaktan çıkar ve soyutlama seviyeleri arasında gezinmenin bir yöntemi haline gelir.

Kavramsal mimari ağacı, kaynak kodu ağacı ve semantik görselleştirmeler aynı ilişkisel altyapı üzerinden birbirine bağlanabilir.

## 13. Kavramsal Bütünlük

| Kavram                             | İşlevi                                                                          |
| ---------------------------------- | ------------------------------------------------------------------------------- |
| Fractal Architecture               | Mimari bütünlerin oluşumu, ilişkileri ve gelişimi.                              |
| Progressive Disclosure             | Karmaşıklığın aşamalı olarak görünür kılınması.                                 |
| Continuity Across Abstraction      | Soyutlama seviyeleri arasındaki süreklilik.                                     |
| Architecture Mapping               | Mimari ile kaynak kodunun açık biçimde ilişkilendirilmesi.                      |
| Architecture Validation            | Mimari ilişkilerin ve sözleşmelerin denetlenmesi.                               |
| Architectural Recognition          | Mevcut ve yeni ortaya çıkan mimari yapıların tanınması.                         |
| Architecture Drift Detection       | Mimari ile kaynak kodu arasındaki uyuşmazlıkların tespit edilmesi.              |
| Continuous Architectural Alignment | Mimari ile kaynak kodu arasındaki ilişkinin sürekli olarak gözetilmesi.         |
| Code Writing Workbench             | Bu ilkelerin insan ve AI iş birliği içerisinde uygulanabileceği çalışma ortamı. |

## 14. Sonuç

Continuity Across Abstraction bir tasarım ilkesi, Architecture Mapping Layer ise bu ilkenin teknik realizasyonu olarak düşünülebilir.

Architecture Drift Detection ve Continuous Architecture Validation, kurulan ilişkilerin geçerliliğini gözetirken Architectural Recognition, yeni ortaya çıkan yapıların tanınmasını sağlar.

Continuous Architectural Alignment ise bütün bu mekanizmaları ortak bir ilke altında birleştirir.

Nihai amaç, insanın AI desteğiyle kendisinden çok daha büyük yazılım sistemlerinin mimari bütünlüğünü anlayabilmesi, gözetebilmesi ve geliştirebilmesidir.

Sistemin bütünlüğü, değişmezliğinden değil, değişim içerisindeki ilişkilerinin anlaşılabilir ve denetlenebilir olmasından doğar.

---

*28 Kasım 2026 — Kavramsal ve teknik tasarım notu*

*Bu belge bir tasarım önerisidir. Eşleştirme şeması, kimlik mekanizması, analiz araçları ve doğrulama kuralları henüz kesinleştirilmiş veya uygulanmış değildir.*
