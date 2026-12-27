# Code Analysis & Graph Visualization Architecture

*Design Note — agent-tools*

## 1. Objective

`agent-tools` bünyesindeki kod analizi ve görselleştirme araçlarının, aktif yazılım geliştirme süreçlerinde kullanılabilecek bütünleşik bir inceleme sistemi haline getirilmesi.

Sistem, kaynak kodun farklı perspektiflerden incelenebilmesini ve geliştiricinin soyutlama seviyeleri arasında hareket edebilmesini sağlamalıdır.

## 2. Separation of Responsibilities

- **Analysis:** Kaynak kodun incelenmesi ve ilişkilerin tespit edilmesi.
- **Schema:** Grafik veri sözleşmelerinin tanımlanması.
- **Documentation:** Kod bileşenlerine ilişkin açıklayıcı bilginin edinilmesi.
- **Visualization:** Grafiklerin işlenmesi ve kullanıcıya sunulması.

Analiz araçları görselleştirme sisteminden bağımsız çalışabilmelidir.

## 3. Graph Schema Architecture

[Fizibilite ve mimari karar](code-analysis-feasibility.md) doğrultusunda bütün grafik türleri ortak Graph şemasını temel alacak. Üreticiler özelleşmiş şemalara doğrudan uygun çıktı verecek. Viewer bu çıktıları adaptör kullanmadan okuyacak. Uyumsuz değişiklikler yeni bir sözleşme sürümü olarak belgelenecek. Her grafik türü kendi semantiğine uygun genişletilmiş bir JSON Schema'ya sahip olur.

```text
Graph
├── Code Graph
│   ├── Call Graph
│   ├── Data Flow Graph
│   ├── Object & Type Graph
│   ├── Dependency Graph
│   └── Control Flow Graph
└── Semantic Graph
```

Ortak şemanın temel nitelikleri: `graph_type`, `schema_version`, `nodes`, `edges`, `metadata`.

Alt şemalar, geçerli node ve edge türlerini ve bunlara özgü nitelikleri tanımlar.

| Graph | İnceleme alanı |
|---|---|
| Call Graph | Fonksiyon ve metot çağrıları |
| Data Flow Graph | Veri hareketleri ve dönüşümleri |
| Object & Type Graph | Sınıf, obje ve tip ilişkileri |
| Dependency Graph | Modül ve bileşen bağımlılıkları |
| Control Flow Graph | Yürütme yolları ve koşulları |
| Semantic Graph | Kavramsal roller ve anlam ilişkileri |

Her grafik, aynı kod tabanına yöneltilen farklı bir inceleme perspektifidir.

## 4. Graph Registry

Graph Registry, grafik türü ve şema sürümüne göre seçim yapar. Registry, grafik türleri ile bunlara karşılık gelen veri şemaları ve görselleştirme profilleri arasındaki ilişkiyi yönetir.

```yaml
graph_types:
  call_graph:
    schema: call_graph.schema.json
    profile: call_graph
    layout: hierarchical
  data_flow_graph:
    schema: data_flow_graph.schema.json
    profile: data_flow
    layout: directed
  object_type_graph:
    schema: object_type_graph.schema.json
    profile: object_type
    layout: layered
  semantic_graph:
    schema: semantic_graph.schema.json
    profile: semantic
    layout: network
```

```text
Graph JSON
    ↓
Graph Type Identification
    ↓
Graph Registry
    ↓
Schema Validation
    ↓
Rendering Profile
    ↓
Graph Rendering Engine
```

Rendering Profile aşağıdaki görsel ve işlevsel özellikleri yönetebilir:

- Node şekilleri ve stilleri
- Edge stilleri
- Grafik yerleşimi
- Node kartlarında gösterilecek bilgiler
- Filtreleme seçenekleri
- Detay panelleri
- Etkileşim biçimleri

Böylece her grafik türü için bağımsız bir UI geliştirmek yerine ortak ve genişletilebilir bir görselleştirme motoru kullanılabilir.

## 5. Object & Type Graph

Sınıf, obje ve tip ilişkilerinin incelenmesi için ayrı bir kod analizi aracı geliştirilebilir.

İnceleme kapsamı: Classes, Abstract Classes, Dataclasses, Pydantic Models, Protocols, Enums, Type Definitions.

| Edge Kind | Meaning |
|---|---|
| `inherits` | Kalıtım |
| `implements` | Protokol veya arayüz gerçekleştirme |
| `composes` | Kompozisyon |
| `aggregates` | Agregasyon |
| `references` | Referans ilişkisi |
| `instantiates` | Obje oluşturma |
| `contains` | İçerme ilişkisi |
| `depends_on` | Bağımlılık |

UML Class Diagram yaklaşımından faydalanılabilir, ancak sistem UML ile sınırlandırılmamalıdır.

Statik analiz ile tespit edilen sınıf ve tip ilişkileri, çalışma zamanında ortaya çıkan gerçek obje ilişkilerinden ayrı değerlendirilmelidir.

Özellikle Python gibi dinamik dillerde kesin olarak çözümlenemeyen ilişkiler, doğrulanmış ilişkiler gibi sunulmamalıdır.

## 6. Documentation-Driven Visualization

Grafik node'larında ve bilgi kartlarında gösterilecek açıklayıcı bilgiler, mümkün olduğunca doğrudan kaynak koddan edinilmelidir.

MkDocs ekosistemindeki mkdocstrings ve Griffe yaklaşımına benzer şekilde, docstring'ler ve kodun yapısal nitelikleri birer bilgi kaynağı olarak kullanılabilir.

| Information | Source |
|---|---|
| Symbol Name | Source Code |
| Symbol Kind | AST / Code Structure |
| Description | Docstring |
| Signature | Source Code |
| Parameters | Signature & Docstring |
| Return Type | Type Annotation |
| Return Description | Docstring |
| Attributes | Class Definition & Docstring |
| Exceptions | Docstring / Static Analysis |
| Source Location | Source Code |
| Relationships | Code Analysis |

Örnek bir node veri yapısı:

```json
{
  "id": "inventory.planning.WagnerWhitin.solve",
  "kind": "method",
  "name": "solve",
  "signature": "solve(demand: list[float]) -> LotSizingResult",
  "documentation": {
    "summary": "Determine optimal order quantities.",
    "parameters": [
      {
        "name": "demand",
        "description": "Demand quantities for each period."
      }
    ],
    "returns": {
      "description": "Optimal lot-sizing solution."
    }
  },
  "source": {
    "file": "inventory/planning.py",
    "line": 42
  }
}
```

Bu yapı temsili olup kesin veri sözleşmesi değildir.

Docstring'lerin eksik olduğu durumlarda sistem mevcut yapısal bilgileri sunmaya devam edebilmelidir. Eksik açıklamalar otomatik olarak doğrulanmış bilgi gibi üretilmemelidir.

### Single Source of Documentation

Kaynak kodda bulunan açıklamalar, farklı sistemlerde tekrar yazılmak yerine yeniden kullanılmalıdır.

```text
Source Code
├── Structural Information
└── Docstrings
        ↓
Documentation Extraction
        ↓
├── MkDocs Documentation
├── Graph Node Cards
├── Detail Panels
└── Agent Context
```

Böylece Code Documentation Specification, dokümantasyon sitesi ve görselleştirme sistemi arasında ortak bir bilgi temeli oluşturulabilir.

## 7. Progressive Disclosure

Grafik üzerinde bütün bilgilerin aynı anda gösterilmesi zorunlu değildir.

- **Level 1 — Overview:** Symbol name, symbol kind.
- **Level 2 — Node Card:** Signature, docstring summary.
- **Level 3 — Detail Panel:** Full documentation, parameters, return values, relationships, source location.
- **Level 4 — Source Code:** Actual implementation, tests, related code.

Amaç, bilgi yoğunluğu yüksek fakat bilişsel yükü düşük bir inceleme ortamı oluşturmaktır.

## 8. Continuity Across Graphs

Aynı kod sembolü, farklı grafiklerde ortak ve mümkün olduğunca kararlı bir kimliğe sahip olmalıdır.

Bu kimlik, farklı grafikler arasında navigasyon yapılabilmesini sağlar.

Örneğin bir fonksiyon seçildiğinde kullanıcı aynı fonksiyonun Call Graph içerisindeki çağrı ilişkilerini, Data Flow Graph içerisindeki veri ilişkilerini, Object & Type Graph içerisindeki tip ilişkilerini ve Semantic Graph içerisindeki kavramsal rolünü inceleyebilir.

İnceleme nesnesi aynı kalırken inceleme perspektifi değişir.

Bu yaklaşım, Continuity Across Abstraction ve Fractal Architecture ilkeleriyle birlikte değerlendirilebilir.

## 9. Structural Analysis & Semantic Recognition

Deterministik kod analizi ile AI destekli semantik tanıma birbirinden ayrılmalıdır.

**Structural Analysis:** Kaynak kodda tespit edilebilen yapılar ve ilişkiler.

**Semantic Recognition:** Bileşenlerin amaçları, rolleri ve kavramsal ilişkilerine yönelik çıkarımlar.

Tespit edilen, dokümante edilen ve çıkarım yoluyla tanınan bilgiler birbirine karıştırılmamalıdır.

Gerektiğinde bilginin kaynağı ve çözümlenme durumu graph verisi içerisinde temsil edilebilir.

## 10. Proposed Development Roadmap

1. Common Graph Schema
2. Call Graph Schema
3. Graph Registry
4. Existing Graph Viewer Integration
5. Documentation Extraction
6. Documentation-Driven Node Cards
7. Object & Type Graph Tool
8. Existing DFG and CFG integration with specialized schemas
9. Cross-Graph Navigation
10. Source Code Navigation
11. Graph Refresh After Code Changes

## 11. Long-Term Vision: Code Exploration Workbench

Görselleştirme sistemi yalnızca statik grafikler üreten bir araç değil, yazılım geliştirme sürecinde aktif olarak kullanılabilecek bir Code Exploration Workbench haline getirilebilir.

Bu ortam, geliştiricinin kaynak kodu farklı perspektiflerden incelemesini, mimari ilişkileri anlamasını ve ihtiyaç duyduğunda doğrudan implementasyon seviyesine inmesini sağlar.

Özellikle agentic software development süreçlerinde, üretilen kodun anlaşılması, incelenmesi ve mimari bütünlüğünün değerlendirilmesi için kullanılabilir.

**One codebase, multiple perspectives, shared identities, progressive disclosure.**
