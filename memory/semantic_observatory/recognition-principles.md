# Semantic Observatory — Recognition over Definition

**Status:** Design Principles / Proposed Architecture  
**Scope:** Semantic Analysis, AI Inference, UI Representation

## 1. Temel İlke: Tanıma ve Tanımlama Ayrımı

**Tanımlama (Definition)**, bir varlığı belirli kavramsal sınırlar ve kategoriler içerisinde ifade etmektir.

**Tanıma (Recognition)** ise varlığın kendi yapısını, davranışını, ilişkilerini ve bağlamını inceleyerek onun ne olduğunu anlamaya yönelmektir.

Tanıma, tanımlamadan yararlanabilir; fakat tanımlamaya indirgenemez.

**Recognition is not Definition.**

Semantic Observatory'nin temel yaklaşımı, önceden belirlenmiş kategorileri kaynak koda uygulamak yerine, kodun kendi niteliklerinden hareketle semantik anlamını tanımak olmalıdır.

## 2. Semantic Role Recognition

Fonksiyonların rolleri, yalnızca isimlerindeki anahtar kelimelere dayanan deterministik kurallarla belirlenmemelidir.

Bunun yerine AI inference aracılığıyla fonksiyonun kaynak kodu, davranışı, girdileri, çıktıları, açıklamaları ve ilişkileri incelenerek rolü tanınmalıdır.

Roller kısa ve sade isimler biçiminde ifade edilmelidir.

Örnekler:

- Builder
- Parser
- Validator
- Resolver
- Dispatcher
- Coordinator
- Transformer
- Analyzer

Bu isimler kapalı veya zorunlu bir kategori listesi değildir. AI, bağlama uygun yeni roller de tanıyabilir.

Amaç çok sayıda rol üretmek değil, varlığın temel işlevini en isabetli ve sade isimle ifade etmektir.

## 3. Name, Role ve Description Ayrımı

Bu üç alan birbirinden bağımsız tutulmalıdır.

| Alan | Anlamı |
|---|---|
| Name | Fonksiyonun kaynak kodundaki adı |
| Role | AI tarafından tanınan kısa işlevsel kimliği |
| Description | Fonksiyonun ne yaptığının açıklaması |

Kaynak kodda bulunan docstring veya açıklamalar özgün halleriyle korunmalıdır.

AI tarafından üretilen açıklamalar, özgün kaynak açıklamalarından ayrı tutulmalıdır.

Önerilen alanlar:

- `name`
- `role`
- `sourceDescription`
- `inferredDescription`

## 4. Observation, Recognition, Representation

Semantic Observatory üç kavramsal katmanı birbirinden ayırmalıdır.

**Observation — Gözlem**

Kaynak kod, AST, CFG, DFG, CPG, docstring, çağrı ilişkileri ve diğer analiz kanıtları.

**Recognition — Tanıma**

Gözlemlerden hareketle AI tarafından önerilen semantik rol, işlevsel kimlik ve bağlamsal yorum.

**Representation — Temsil**

Tanınan özelliklerin kartlar, grafikler, açıklamalar ve diğer arayüz bileşenleriyle gösterilmesi.

Bu katmanlar birbirine indirgenmemelidir.

## 5. Epistemic Grounding

AI tarafından yapılan tanıma, kesin bir ontolojik hüküm olarak sunulmamalıdır.

Tanıma çıktıları:

- Dayandıkları kanıtlarla ilişkilendirilmeli.
- Kaynak gözlemlerden ayrılmalı.
- Gerekirse alternatif yorumlara izin vermeli.
- Yeniden değerlendirilebilir ve düzeltilebilir olmalı.

**Tanıma sonucu, tanınan varlığın kendisi değildir.**

## 6. Sembolik Temsilin İsteğe Bağlılığı

Element sembolleri ve sembolik faz sınıflandırmaları Semantic Observatory'nin zorunlu bileşenleri olmamalıdır.

Bunlar gerektiğinde etkinleştirilebilen isteğe bağlı yorumlama veya görselleştirme katmanları olarak korunabilir.

Temel semantik analiz, belirli bir sembolik sistemin kategorilerine bağımlı olmamalıdır.

## 7. Mimari Yönelim

Mevcut `semantic_observatory_pipeline` içindeki deterministik `flat_view_role_phase_v1` sınıflandırması, ileride AI destekli bir `semantic_recognition` katmanıyla değiştirilebilir veya geçiş sürecinde birlikte kullanılabilir.

Önerilen akış:

`Semantic Analysis → Semantic Recognition → UI Representation`

Bu yaklaşım mevcut analiz araçlarını ve kanonik veri çıktılarını korurken, tanıma sürecini görselleştirmeden bağımsız hale getirmeyi amaçlar.

## 8. Nihai Tasarım İlkesi

**Recognition before Classification.**

Sınıflandırma, tanımanın yerine geçmemelidir. Gerekli olduğunda tanıma sürecinin sonucunda kullanılabilecek bir soyutlama olmalıdır.

Semantic Observatory'nin amacı, varlıkları önceden hazırlanmış kategorilere yerleştirmekten ziyade, onların kendi bağlamlarında anlaşılmasını ve bu anlayışın kullanıcı tarafından incelenebilmesini sağlamaktır.