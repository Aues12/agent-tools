# Code Symbol Index & Multi-File Analysis

*Design Note — agent-tools*

Related: [Code Analysis & Graph Visualization Architecture](code-analysis-and-visualization.md), [Griffe Integration](griffe-integration.md).

## 1. Objective

Mevcut kod analizi araçlarının inceleme kapsamını tekil dosyalardan modül, paket ve proje seviyesine genişletmek.

Farklı dosyalarda bulunan kod bileşenlerinin ortak bir sistem içerisinde tanınabilmesini, erişilebilir olmasını ve aralarındaki ilişkilerin analiz edilebilmesini sağlamak.

## 2. Code Symbol Index as an Information Access Layer

Code Symbol Index, bağımsız bir bilgi üretim veya kod analizi mekanizması olarak değil, **bilgi erişim katmanı** olarak konumlandırılmalıdır.

Mevcut Semantic AST ve Semantic Cards araçları tarafından üretilen bilgileri indeksleyerek erişilebilir hale getirmelidir.

Temel sorumlulukları:

- Sembollere ortak kimlikler üzerinden erişim.
- Proje genelinde sembol arama.
- Sembollerin kaynak konumlarının belirlenmesi.
- Dosyalar arası sembol çözümlemeye altyapı sağlanması.
- Farklı grafikler arasında navigasyon.

Docstring, signature ve diğer bileşen bilgileri Semantic Cards içerisinde muhafaza edilmeli; Index gereksiz veri tekrarına sebep olmamalıdır.

## 3. Expansion of Analysis Scope

Mevcut analiz araçları ağırlıklı olarak tekil Python dosyaları üzerinde çalışmaktadır.

İleride inceleme kapsamı kademeli olarak genişletilebilir.

| Analysis Scope | Observation Target |
|---|---|
| Function | Tekil fonksiyon |
| Class | Sınıf ve bileşenleri |
| File / Module | Tekil kaynak dosyası veya Python modülü |
| Package | Birbiriyle ilişkili modüller |
| Project | Projenin bütünsel kod mimarisi |

Her inceleme kapsamı, kendi alt seviyelerindeki analizlerden faydalanabilmelidir.

Bu genişleme, mevcut analiz araçlarının yeniden yazılmasını değil, ürettikleri bilgilerin daha geniş bir bağlam içerisinde bütünleştirilmesini hedeflemelidir.

## 4. Multi-File Analysis

Birden fazla kaynak dosyasını kapsayan analizlerde aşağıdaki kabiliyetler geliştirilebilir:

- Cross-file function call analysis.
- Import and dependency analysis.
- Cross-module class and type relationships.
- Symbol resolution.
- Package-level architectural analysis.
- Cross-file data flow analysis.

Dosyalar arası veri akışı gibi daha karmaşık analizler, yalnızca mevcut çıktıların birleştirilmesini değil, yeni analiz mekanizmalarının geliştirilmesini de gerektirebilir.

Statik olarak çözümlenemeyen ilişkiler kesin bilgi olarak sunulmamalıdır.

## 5. Shared Symbol Identity

Farklı analiz araçlarının aynı kod bileşenine ortak bir kimlik üzerinden referans verebilmesi sağlanmalıdır.

Sembol kimliği oluşturulurken modül yolu, qualified name, sembol türü ve gerektiğinde kaynak konumu dikkate alınabilir.

Bu kimlikler, farklı grafikler arasında süreklilik tesis etmek için kullanılabilir.

## 6. Incremental Indexing

Proje ölçeğindeki analizlerde bütün kod tabanının her değişiklik sonrasında yeniden analiz edilmesi gerekmeyebilir.

İleride değiştirilen dosyaların ve bu değişikliklerden etkilenen ilişkilerin yeniden analiz edilmesini sağlayan bir incremental indexing mekanizması geliştirilebilir.

Index, kaynak kodun güncel durumuyla tutarlılığını korumalıdır.

## 7. Architectural Principle

Mevcut bilgi üretim mekanizmaları korunmalı ve yeni kabiliyetler bunların üzerine inşa edilmelidir.

Code Symbol Index'in amacı yeni bir bilgi kaynağı oluşturmak değil, mevcut bilgilerin daha geniş bir inceleme alanı içerisinde erişilebilir ve ilişkilendirilebilir olmasını sağlamaktır.

Bu yaklaşım, Fractal Architecture, Progressive Disclosure ve Continuity Across Abstraction ilkeleriyle birlikte değerlendirilebilir.

**Expand the scope of observation without duplicating the mechanisms of observation.**

## 8. Analysis Artifacts — önerilen yerleşim

İlk analizden sonra sorgular güncel kayıtları yeniden kullanabilir. Dosya yolu
modül klasörüne aktarılırken uzantı da korunur. Böylece `pkg.py` ile
`pkg/__init__.py` için farklı dizinler oluşur.

```text
.analysis/
├── manifest.json
├── modules/
│   └── inventory/
│       └── planning.py/
│           ├── semantic_cards.json
│           ├── call_graph.json
│           ├── dfg.json
│           └── cfg.json
├── indexes/symbol_index.json
├── graphs/project_call_graph.json
└── cache/semantic_ast/
```

Manifest kaynak yolunu, içerik özetini, analiz ayarlarını, çıktı konumlarını
ve kimlik sürümünü eşleştirir. Yalnızca istenen çıktılar saklanır. İndeks
kimlik, ad, hiyerarşik ad, tür, kaynak konumu ve üst sembol kimliğini taşır.
Dokümantasyon ve ilişkiler kart dosyasından okunur.

Semantic Cards v2 yol tabanlı kimlikleri kullanıyor. Proje indeksi kurulurken
harici proje kökü açıkça belirlenmeli. Yolsuz girdiler tek analizle sınırlı
tutulmalı. Bu dizin yapısı taslak aşamasında, araçlar otomatik olarak yazmaz.
