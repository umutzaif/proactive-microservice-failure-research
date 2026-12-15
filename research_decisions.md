# Araştırma Kararları Kaydı

Bu belge akademik kararların, gerekçelerinin ve değişiklik geçmişinin tek kaynağıdır. Operasyonel uygulama bu kararları sessizce değiştiremez.

## Durum etiketleri

- **Kabul edildi:** Araştırma tasarımının bağlayıcı parçası.
- **Pilot varsayımı:** Pilot veriden sonra onaylanacak veya değiştirilecek.
- **Ertelendi:** İlk çalışma kapsamı dışında.
- **Açık:** Karar için kanıt veya kullanıcı seçimi gerekiyor.

## D-001 - Araştırmanın çekirdek iddiası

- Durum: **Kabul edildi**
- Karar: Hata öncesi telemetriden üretilen kalibre edilmiş hata adaylarının, kanıta bağlı LLM doğrulamasıyla filtrelenmesinin erken uyarı false-positive oranına ve root-cause service sıralamasına etkisi ölçülecek.
- Gerekçe: MULAN ve GALR nedeniyle `LLM + multimodal telemetry + graph RCA` birleşimi tek başına özgün değildir. Ayrım pre-failure horizon, leakage-free değerlendirme ve doğrulamanın ölçülebilir etkisidir.

## D-002 - İlk çalışma kapsamı

- Durum: **Kabul edildi**
- Dahil:
  - belirli horizon içinde fault-class prediction,
  - evidence-grounded LLM verification,
  - root-cause service ranking.
- Ertelendi:
  - recovery planı,
  - propagation-path ground truth ve tahmini,
  - affected-services tahmini,
  - çoklu eşzamanlı hata,
  - LLM tabanlı sayısal time-to-failure.

## D-003 - Deney platformu

- Durum: **Pilot varsayımı**
- Birincil tercih: Online Boutique.
- Yedekler: SockShop, ardından Train Ticket.
- Pilot kabul ölçütü: Seçili serviste kontrollü CPU stress uygulanabilmeli; log, metric ve trace aynı zaman ekseninde toplanabilmeli; kullanıcıya yansıyan failure/SLO zamanı enjeksiyon zamanından ayrı kaydedilebilmeli.

## D-004 - İlk hata sınıfları

- Durum: **Pilot varsayımı**
- Erken tahmin adayları: CPU stress, kademeli network delay, gelişen service degradation.
- RCA kontrol senaryosu: Ani pod kill/failure.
- Kural: Doğal öncül sinyali bulunmayan ani hata “erken tahmin edildi” şeklinde raporlanamaz.

## D-005 - Zaman tanımları

- Durum: **Kabul edildi**
- `injection_start`: Pertürbasyonun başladığı zaman.
- `first_symptom`: Önceden tanımlanmış ilk telemetri semptomu.
- `failure_manifestation`: Kullanıcıya yansıyan hata veya SLO ihlalinin ilk zamanı.
- `recovery_time`: Sistemin kararlı normal duruma dönüş zamanı.
- Kural: `injection_start`, otomatik olarak `failure_manifestation` kabul edilmeyecek.

## D-006 - Pencere ve horizon

- Durum: **Pilot varsayımı**
- Pencere: 5 saniye.
- Gözlem: 30 pencere / 150 saniye.
- Ana prediction horizon: 30 saniye.
- Duyarlılık analizi: 15 ve 60 saniye.

## D-007 - Veri bölme

- Durum: **Kabul edildi**
- Ayrım birimi: Bağımsız fault run/incident.
- Yasak: Aynı koşudan türetilen komşu pencerelerin train, validation ve test kümelerine dağılması.
- Ek testler: unseen severity/workload ve mümkünse unseen service.

## D-008 - LLM rolü

- Durum: **Kabul edildi**
- LLM sınıflandırıcının yerine geçmez; temporal adayın kanıtlarla desteklenip desteklenmediğini değerlendirir.
- Çıktı: `supported`, `uncertain`, `contradicted`.
- Zorunlu alanlar: evidence ID, counter-evidence, assumptions, missing information.
- Yasak: LLM çıktısındaki serbest yüzdeyi kalibre edilmiş olasılık kabul etmek; otonom recovery eylemi yürütmek.

## D-009 - Model ilerleme sırası

- Durum: **Kabul edildi**
- Temporal: rule baseline -> logistic/XGBoost -> GRU -> gerekirse daha karmaşık model.
- RCA: anomaly/trace ranking -> tabular node ranker -> GCN -> GAT.
- Kural: Basit baseline geçilmeden daha karmaşık mimari ana model ilan edilmeyecek.

## D-010 - Birincil metrikler

- Durum: **Kabul edildi**
- Prediction: event-level AUPRC, macro-F1, false alarms/hour, event detection rate, lead time, Brier/ECE.
- LLM: false-positive reduction, recall değişimi, abstention rate, evidence precision/recall, latency ve maliyet.
- RCA: Top-1, Top-3 ve MRR.

## D-011 - Bilimsel deney başlangıç kapıları

- Durum: **Kabul edildi**
- P1-CPU-001 ancak dört bağımsız kapının tamamı geçildikten sonra başlatılabilir:
  1. **Telemetry merge kapısı - GEÇTİ:** `P1-TELEMETRY-EXPORT-001` bileşenleri PR #10 ile `main` dalına alındı; yerel `main` ve `origin/main` `f650bdd` revisionında senkronlandı.
  2. **Host stability kapısı - GEÇTİ:** `P1-HOST-STABILITY-002` kapsamında temiz boot sonrasında iki ayrı 30 dakikalık aktif yük gözlemi ile bir 10 dakikalık tam E2E kapanış tamamlandı. Yeni WHEA Event 17, bugcheck veya Kernel-Power Event 41 oluşmadı. Son koşunun log, metric, trace ve finalization doğrulamaları geçti.
  3. **Uzun pencere trace export kapısı - GEÇTİ:** `P1-TRACE-CHUNK-LIVE-001` kapsamında 30 dakikadan uzun gerçek yükte 49/49 parça doğrulandı. Maksimum parça 924/5000 trace içerdi; global trace ID tekilleştirmesi, finalization ve offline receipt doğrulaması geçti.
  4. **Schema v3 merge kapısı - GEÇTİ:** İki commit PR #12 ile `main` dalına merge edildi; yerel `main` ve `origin/main` `c29e2b2` revisionında senkronlandı.
- Pipeline'ın işlevsel olarak doğrulanması tek başına host kararlılığı veya uzun pencere veri bütünlüğü kanıtı değildir.
- Dört başlangıç kapısının tamamı geçmiştir. `P1-CPU-001`, protokoldeki benzersiz run ID, metadata, yük profili ve kontrollü fault koşulları korunarak başlatılabilir.
- `P1-HOST-STABILITY-001`, önceki boot dönemindeki WHEA ve bugcheck kanıtıyla `invalid` olarak korunur; `P1-HOST-STABILITY-002` bu kaydı silmez.
- Açık kapılar sırasında üretilen telemetry yalnızca tooling veya altyapı doğrulaması olarak etiketlenir ve bilimsel dataset'e alınmaz.

## D-012 - Normal baseline workload tekrarlanabilirliği ve metadata mühürleme

- Durum: **Kabul edildi mevcut protokolün teknik uygulaması**
- `P1-CPU-001` normal baseline workload'u, repository içinde sürümlenen bir JSON profil ile sabitlenir. Profil; image, kullanıcı sayısı, spawn rate, bekleme dağılımı, task ağırlıkları, seed, Locust/Faker sürümleri ve `locustfile.py` SHA-256 değerini içerir.
- Aynı pozitif seed hem Python `random` hem Faker üreticisine çalışma zamanında uygulanır. Seed'in yalnız metadata'ya yazılması yeterli kabul edilmez.
- Bilimsel metadata; run kimliği, kod/config revisionları, workload profile kimliği/hash'i, UTC evreleri ve run öncesi/sonrası host-health sayaçlarını içerir. Geçerli metadata ve profil final receipt içine kopyalanıp checksum ile mühürlenir.
- Alternatifler: Upstream loadgenerator'ı seedsiz kullanmak reddedildi; özel image üretmek bu aşamada gereksiz bakım ve supply-chain yüzeyi oluşturduğu için ertelendi.
- Fayda: Aynı deney girdisinin sonradan bağımsız olarak incelenmesi ve metadata ile gerçek deployment arasındaki uyuşmazlıkların reddedilmesi.
- Bedel: Aynı seed eşzamanlı isteklerin tamamlanma sırasını deterministik yapmaz; Faker tekrar üretilebilirliği aynı sürüm ve aynı çağrı sırasına bağlıdır. Bu sınırlılık workload profilinde açıkça tutulur.
- Bu karar workload ve kanıt bütünlüğünü uygular; run süresini, fault protokolünü, SLO'yu veya akademik kapsamı değiştirmez.

## D-013 - Deployment sonrası etkin run-ID kapısı

- Durum: **Kabul edildi mevcut protokolün teknik geçerlilik kapısı**
- Karar: Bilimsel lifecycle, collector ve Prometheus için beklenen run ID'nin ConfigMap, pod rollout ve runtime kanıtları aynı anda doğrulanmadan başlatılmaz. Prometheus'ta beklenen kimlikle gerçek metric serisi oluşması zorunludur.
- Gerekçe: `ob-cpu-normal-001`, ConfigMap güncel olduğu halde Prometheus process'i eski config'i bellekte tuttuğu için run-scoped metric üretmeden tamamlandı ve `invalid` oldu.
- Alternatifler: Operatörün elle rollout restart yapmasına güvenmek kırılgan olduğu için tek başına reddedildi. Yalnız ConfigMap metnini kontrol etmek çalışan process durumunu kanıtlamadığı için reddedildi. Her run için yeni observability image üretmek gereksiz bakım maliyeti nedeniyle seçilmedi.
- Uygulama: Run ID, collector ve Prometheus pod-template annotation'ına eklenir; değişiklik otomatik rollout tetikler. Bağımsız verifier ConfigMap, canlı pod annotation, Prometheus runtime config ve run-scoped metric query katmanlarını sınar.
- Fayda: Yanlış run-ID ile sessiz metric kaybı bilimsel pencere başlamadan reddedilir; operatörün doğru komutu hatırlamasına bağımlılık azalır.
- Bedel ve sınırlılık: Kapı deployment süresini en fazla tanımlı metric bekleme timeout'u kadar uzatır. Collector için doğrudan etkin-config API'si bulunmadığından ConfigMap + yeni pod annotation + Ready durumu birlikte dolaylı runtime kanıtıdır.
- Bu karar workload, süre, fault sınıfı, SLO veya akademik kapsamı değiştirmez.

## D-014 - İlk CPU-stress hedef servisi

- Durum: **Kabul edildi pilot kalibrasyon kararı**
- Karar: İlk CPU-stress kalibrasyon hedefi `recommendationservice` olarak seçildi.
- Gerekçe: Geçerli `ob-cpu-normal-002` normal-baseline penceresinde recommendationservice ortalama 11,962 mCPU, p95 41,982 mCPU ve 1.078 kullanıcı-yolu spanı üretti; checkoutservice karşılıkları 1,225 mCPU, 7,074 mCPU ve 340 spandır. Recommendationservice 539 düzenli `ListRecommendations` çağrısı ve basit ProductCatalog bağımlılığıyla fault etkisini zaman içinde ölçmek için daha güçlü adaydır.
- Alternatif: `checkoutservice`, daha geniş downstream kullanıcı etkisi ve zengin JSON logları nedeniyle değerlendirildi; ancak aynı workload'ta yalnız 26 `PlaceOrder` çağrısı bulunması ilk CPU ramp kalibrasyonunda seyrek örnekleme riski oluşturdu.
- Fayda: Daha yoğun normal trafik, ölçülebilir CPU sinyali ve daha basit causal yol; hedef etkisi ile downstream semptom ayrımını kolaylaştırır.
- Bedel ve sınırlılık: Karar tek geçerli normal baseline'a dayanır ve fault yanıtını kanıtlamaz. Servis içindeki seed edilmemiş Python `random.sample` öneri içeriğine değişkenlik ekler. İlk kalibrasyon semptom veya gecikmeli SLO etkisi üretmezse hedef karar protokole göre yeniden açılır.
- Karar workload profilini, SLO'yu, fault şiddetini veya run zaman çizelgesini değiştirmez.

## D-021 - Fault lifecycle UTC kaynağı

- Durum: **Kabul edildi; yalnız yeni `cpu-recommendation-low-v3` ve yeni run ID için geçerli**
- Karar: Bilimsel fault başlangıç/bitiş UTC değerleri, worker'ın canonical `started` ve `completed` olaylarından alınır. Dış `kubectl exec` taşıma UTC değerleri tanısal kanıt olarak ayrıca korunur fakat fault fazını tanımlamaz. Worker duvar saati ve monotonic süreleri ayrı ayrı `420 +/- 5` saniye kapısından geçmelidir.
- Gerekçe: `ob-cpu-low-006` worker'da `420,000` saniye sürmesine rağmen taşıma ek yükü outer exec aralığını `425,313` saniyeye çıkardı; dış çağrı zamanı gerçek fiziksel etkinin sınırı değildir.
- Alternatifler: Toleransı post hoc genişletmek, sonucu gördükten sonra kabul kuralını değiştireceği için reddedildi. Yalnız monotonic süre kullanmak UTC ile telemetry hizalamasını kanıtlamadığı için reddedildi. Yalnız worker UTC kullanmak saat sıçramasını yakalamadığı için tek başına yetersiz görüldü.
- Fayda: Fault fazı gerçek worker etkinliğiyle hizalanır; taşıma gecikmesi ayrıca görünür kalır ve iki bağımsız saat ölçümü birbirini sınar.
- Bedel ve sınırlılık: Worker sistem UTC saatine güvenir; bu nedenle canonical biçim, sıra, wall-duration ve monotonic-duration kapılarının birlikte geçmesi gerekir. `ob-cpu-low-006` retroaktif kabul edilmez ve invalid kalır.

## D-022 - Worker kaynak hash canonicalization

- Durum: **Kabul edildi teknik tekrarlanabilirlik kapısı; yalnız yeni `cpu-recommendation-low-v4` ve yeni run ID için geçerli**
- Karar: Worker kaynak metni SHA-256 öncesinde UTF-8 BOM'suz ve LF satır sonlu canonical byte dizisine dönüştürülür; normalizasyon yöntemi profil ve injector kanıtında açıkça yazılır.
- Gerekçe: `ob-cpu-low-007` profilindeki LF byte hash'i ile Windows checkout'un CRLF byte hash'i farklı olduğu için injector fault başlamadan fail-closed durdu. Kaynak semantiği aynıydı fakat platforma bağlı working-tree byte dizisi farklıydı.
- Alternatifler: Hash kontrolünü kaldırmak bütünlük kapısını yok edeceği için reddedildi. Yalnız `.gitattributes` kullanmak mevcut checkout ve harici kopyalarda örtük davranışa güvendiği için tek başına seçilmedi. v3 hash'ini değiştirmek immutable ön-kaydı retroaktif değiştireceği için reddedildi.
- Fayda: Aynı kaynak metni Windows/Linux checkout'larında aynı kimliğe sahip olur; gerçek içerik değişikliği yine hash'i değiştirir ve reddedilir.
- Bedel ve sınırlılık: Normalizasyon yalnız metin worker için tanımlıdır; binary injector'larda raw-byte hash gerekir. `ob-cpu-low-007` invalid kalır ve yeniden kullanılmaz.

## D-023 - Worker lifecycle event koleksiyonu dönüşümü

- Durum: **Kabul edildi teknik fail-closed düzeltmesi; bilimsel sözleşme değişmez**
- Karar: Injector'ın `Generic.List[object]` event koleksiyonu lifecycle resolver'ın `object[]` parametresine açık `.ToArray()` ile aktarılır ve test aynı canlı koleksiyon şeklini kullanır.
- Gerekçe: `ob-cpu-low-008` hash ve 420 saniyelik worker yürütmesini geçti; Windows PowerShell 5.1 `@($events)` array-subexpression dönüşümünde `Argument types do not match` vererek lifecycle kanıtını reddetti.
- Alternatifler: Resolver tipini belirsiz bırakmak hata yüzeyini gizlediği için seçilmedi. 008'i sonradan finalize etmek immutable lifecycle zincirini ihlal edeceği için reddedildi.
- Fayda: Test verisi ile canlı injector koleksiyon şekli eşleşir; started/completed UTC ve süre kanıtı kayıpsız resolver'a ulaşır.
- Bedel ve sınırlılık: Düzeltme PowerShell koleksiyon bağlamaya özgüdür; worker, fault şiddeti, süre, SLO ve kabul eşiklerini değiştirmez. `ob-cpu-low-008` invalid kalır.

## D-024 - İlk orta şiddetli CPU profili

- Durum: **Kabul edildi; fault sonucu görülmeden ön-kayıtlı kalibrasyon kararı**
- Karar: `recommendationservice` için `cpu-recommendation-medium-v1`; 100m ek CPU talebi, 120 sn ramp, 300 sn steady, 300 sn cooldown ve en az 50m steady-minus-baseline fiziksel etki kapısı kullanılır. Workload, seed, SLO, hedef, coverage ve lifecycle kapıları değişmez.
- Gerekçe: Üç geçerli düşük run 50,349m ortalama fiziksel artışı %3,576 CV ile tekrarladı fakat hiçbirinde SLO manifestation oluşmadı. Yalnız talebi iki katına çıkarmak severity etkisini diğer değişkenlerden ayırır ve 200m limit altında headroom bırakır.
- Alternatifler: 75m daha güvenli fakat yeniden null manifestation riski yüksek; 125m daha güçlü fakat throttling/limit etkisini severity ile karıştırma riski daha yüksek olduğu için ilk medium kalibrasyonda seçilmedi.
- Fayda: Düşük profile göre kontrollü tek-değişken karşılaştırması ve gecikmeli SLO manifestation olasılığını sınama.
- Bedel ve sınırlılık: İlk run yine null olabilir; 200m limit nedeniyle throttling artabilir. Sonuç high severity'yi, SLO değişikliğini veya dataset kabulünü otomatik yetkilendirmez.

## D-025 - Orta şiddetli CPU kalibrasyonu bağımsız tekrarları

- Durum: **Kabul edildi; ilk medium sonucu sonrasında koşulları değiştirmeyen tekrar kararı**
- Karar: Geçerli `ob-cpu-medium-001`, aynı `cpu-recommendation-medium-v1`, workload, seed, SLO, hedef, lifecycle ve geçerlilik kapılarıyla iki bağımsız run (`ob-cpu-medium-002` ve `ob-cpu-medium-003`) kullanılarak tekrarlanır. Her run ayrı canonical revision, artifact, host-health ve receipt zinciriyle kapanır.
- Gerekçe: `ob-cpu-medium-001` requested 100m altında `+101,910m` fiziksel artışı doğruladı fakat manifestation üretmedi. Tek run, medium fiziksel etki ve null manifestation davranışını sistem varyansından ayırmaya yetmez.
- Alternatifler: Doğrudan high severity'ye geçmek tek medium gözlemini genelleyerek severity ile run varyansını karıştıracağı için reddedildi. Tek medium tekrar daha az maliyetli olsa da üç-run betimsel varyans özeti sağlamadığı için seçilmedi.
- Fayda: Üç geçerli aday elde edilirse medium fiziksel actuation varyansı ve manifestation tutarlılığı, düşük şiddet setiyle aynı yöntemle betimsel olarak karşılaştırılabilir.
- Bedel ve sınırlılık: İki uzun lifecycle daha gerekir ve her ikisi de null manifestation üretebilir. Ön-kayıt high severity, farklı workload, SLO değişikliği, model eğitimi veya nedensel genelleme yetkisi vermez.

## D-026 - cAdvisor lifecycle CPU serisi seçimi

- Durum: **Kabul edildi teknik fail-closed düzeltmesi; `ob-cpu-medium-002` invalid kalır**
- Karar: Aynı pod/container için birden fazla cAdvisor CPU counter serisi olduğunda fiziksel-etki analizi, baseline ve steady fazlarının her ikisinde örnek taşıyan tam olarak bir seriyi seçer. Sıfır veya birden fazla uygun seri reddedilir; throttling yalnız seçilen CPU serisinin aynı cgroup `id` değerinden alınır.
- Gerekçe: `ob-cpu-medium-002` arşivinde warm-up sırasında biten 56 örnekli eski container serisi ile lifecycle'ı kapsayan 266 örnekli aktif seri birlikteydi. Önceki son-eşleşme davranışı eski serinin aktif seriyi ezmesine ve `0/0` interval sonucuna yol açtı.
- Alternatifler: Serileri toplamak counter resetlerini ve farklı cgroup yaşamlarını karıştıracağı için reddedildi. En uzun seriyi koşulsuz seçmek ölçüm fazlarını gerçekten kapsadığını kanıtlamadığı için seçilmedi. `002`yi tanısal replay ile retroaktif geçerli yapmak immutable close-run zincirini ihlal edeceği için reddedildi.
- Fayda: Pre-run container restart kalıntıları aktif lifecycle serisini sessizce gölgeleyemez; belirsizlik açık hata olur. Eski-kısa/aktif-uzun pozitif fixture ve iki-tam-seri negatif fixture bağımsız doğrulama sağlar.
- Bedel ve sınırlılık: Seçim lifecycle UTC doğruluğuna bağlıdır. Gerçekten iki tam seri varsa otomatik birleştirme yapılmaz ve run invalid kalır. Fault profili, fiziksel eşik, coverage, workload, seed ve SLO değişmez.

## D-027 - Eksik üçüncü geçerli medium adayının yeni run ile tamamlanması

- Durum: **Kabul edildi ön-kayıt; ayrı yürütme onayı gerekir**
- Karar: Invalid `ob-cpu-medium-002` yerine, D-025 üç-geçerli-run setini tamamlamak amacıyla yeni benzersiz `ob-cpu-medium-004` adayı kullanılır. `cpu-recommendation-medium-v1`, workload, seed, SLO, hedef, süreler, coverage, fiziksel-etki, lifecycle, host ve receipt kapıları değişmez; D-026 seri seçimi uygulanır.
- Gerekçe: `ob-cpu-medium-001` ve `ob-cpu-medium-003` geçerlidir; `002` final receipt oluşmadan fail-closed reddedildiği için tekrarlanabilirlik setine katılamaz. Üçüncü geçerli aday olmadan ön-kayıtlı betimsel medium varyans özeti tamamlanamaz.
- Alternatifler: `002`yi tanısal replay ile sete almak immutable kapanış ilkesini ihlal ettiği için reddedildi. İki geçerli run ile özeti dondurmak D-025 ölçütünü sonuç sonrasında gevşeteceği için reddedildi. Doğrudan high severity'ye geçmek medium varyans belirsizliğini severity etkisiyle karıştıracağı için seçilmedi.
- Fayda: D-025 hedefi yeni ve bağımsız bir lifecycle ile tamamlanabilir; invalid run kayıt ve metodolojik değerini korur.
- Bedel ve sınırlılık: Bir uzun run daha gerektirir ve yine invalid ya da null manifestation olabilir. Ön-kayıt yüksek şiddet, farklı workload, SLO değişikliği, nedensel etki veya model başarısı iddiası oluşturmaz.

## D-028 - İlk yüksek şiddetli CPU profili

- Durum: **Kabul edildi; fault sonucu görülmeden ön-kayıtlı kalibrasyon kararı**
- Karar: `recommendationservice` için `cpu-recommendation-high-v1`; 150m ek CPU talebi, 120 sn ramp, 300 sn steady, 300 sn cooldown ve en az 75m steady-minus-baseline fiziksel etki kapısı kullanılır. Workload, seed, SLO, hedef, coverage, D-026 seri seçimi ve lifecycle kapıları değişmez. İlk aday `ob-cpu-high-001` olur.
- Gerekçe: Üç geçerli medium run 99,649m ortalama fiziksel artışı %4,947 CV ile tekrarladı fakat hiçbirinde SLO manifestation oluşmadı. Yalnız requested severity'yi 150m'ye çıkarmak, diğer değişkenleri sabit tutarken 200m limit altında yaklaşık 33–40m gözlenen headroom bırakır. 75m fiziksel kapı, low/medium profillerindeki requested etkinin en az %50'si sözleşmesini korur.
- Alternatifler: 125m, medium 100m'den zayıf ayrışma ve yeniden null riskini artırdığı için seçilmedi. 175m, normal 10–17m CPU tüketimiyle 200m limite fazla yaklaşarak severity etkisini yoğun throttling ile karıştırabilir. Hedef servisi veya workload'u aynı anda değiştirmek tek-değişken karşılaştırmasını bozacağı için reddedildi.
- Fayda: Üçüncü severity kademesi, sabit bağlamda daha güçlü fakat bounded CPU etkisini ve olası gecikmeli manifestation'ı sınar.
- Bedel ve sınırlılık: High run yine null olabilir veya limit kaynaklı throttling artabilir. Bu profil post-hoc SLO değişikliği, farklı workload/service, model eğitimi veya yüksek şiddetin güvenli olduğu iddiasını yetkilendirmez.

## D-029 - Yüksek şiddetli CPU kalibrasyonu bağımsız tekrarları

- Durum: **Kabul edildi; koşulları değiştirmeyen iki tekrar ön-kaydı**
- Karar: Geçerli `ob-cpu-high-001`, aynı `cpu-recommendation-high-v1`, workload, seed, SLO, hedef, coverage, D-026 seri seçimi, lifecycle ve geçerlilik kapılarıyla iki bağımsız run (`ob-cpu-high-002` ve `ob-cpu-high-003`) kullanılarak tekrarlanır. Her run ayrı canonical revision, artifact, host-health ve receipt zinciriyle kapanır.
- Gerekçe: `ob-cpu-high-001` `+146,589m` fiziksel artış ve tek izole latency ihlaliyle null manifestation sonucunu yalnız bir run'da gösterdi. Tek run high fiziksel etki, throttling ve manifestation davranışını sistem varyansından ayırmaya yetmez.
- Alternatifler: Tek tekrar daha az maliyetli olsa da üç-run betimsel varyans özeti sağlamadığı için seçilmedi. Doğrudan workload veya target değiştirmek severity tekrarlanabilirliğiyle yeni bağlam etkisini karıştıracağı için reddedildi. Tek latency ihlaline dayanarak SLO'yu gevşetmek post-hoc olduğu için reddedildi.
- Fayda: Üç geçerli aday oluşursa high fiziksel actuation, throttling ve manifestation tutarlılığı low/medium setleriyle aynı betimsel yöntemle karşılaştırılabilir.
- Bedel ve sınırlılık: İki uzun lifecycle daha gerekir; sonuçlar invalid veya null olabilir. Ön-kayıt farklı workload/service, SLO değişikliği, model eğitimi, pre-failure başarı veya nedensel genelleme yetkisi vermez.

## D-030 - İkinci workload seviyesi için fault'suz kapasite kalibrasyonu

- Durum: **Kabul edildi; sonuç görülmeden ön-kayıtlı seçim prosedürü**
- Karar: Mevcut 10-kullanıcı referansı, 15 ve 20 eşzamanlı kullanıcı adaylarıyla fault uygulanmadan karşılaştırılır. Image, replica, spawn rate `1/s`, bekleme dağılımı, task ağırlıkları, seed `1`, sampling ve `300 sn warm-up + 300 sn measurement` sabit kalır. Seed `20260810` ile aday sırası `20 -> 10 -> 15` olarak dondurulur.
- Seçim: En yüksek aday; active run-ID, 15-pod lifecycle, schema-v3 telemetry ve host `0/0/0` kapılarını geçer, dondurulmuş SLO'da manifestation üretmez, frontend request yoğunluğunu ölçülen 10-user kontrole göre en az `1,30x` artırır ve recommendationservice ortalama CPU'sunu en fazla `25m` tutarsa seçilir. 20 geçmezse 15 değerlendirilir; ikisi de geçmezse ikinci workload seçilmez ve eşikler gevşetilmez.
- Gerekçe: P3 en az iki workload seviyesi ister; workload fault severity ile karışırsa model trafik yoğunluğunu fault sinyali sanabilir. 25m CPU kapısı, 200m limit ve mevcut +150m high talep sonrasında en az 25m nominal ortalama headroom korur.
- Alternatifler: Kanıtsız doğrudan 20 user seçmek; spawn rate ile user sayısını birlikte değiştirmek; fault sonuçlarına göre workload seçmek ve 25 user gibi daha agresif ilk aday kullanmak reddedildi. Bunlar sırasıyla kararlılık belirsizliği, çoklu-değişken karışması, outcome leakage ve host/headroom riski yaratır.
- Sonraki plan: Seçilen workload için üç geçerli normal baseline toplanır. Ardından low/medium/high profillerinin her biri iki kez, seed `20260810` ile dondurulmuş `medium-2, low-2, high-1, high-2, low-1, medium-1` sırasında yürütülür. Invalid run'lar korunur ve aynı koşullarda yeni ID ile tamamlanır.
- Fayda: İkinci workload kararı fault outcome'undan bağımsız, yeniden hesaplanabilir ve falsifiye edilebilir olur; P3'te severity-workload ayrımı korunur.
- Bedel ve sınırlılık: Üç kapasite koşusu ve en az dokuz sonraki bilimsel run gerekir. Frontend span rate gerçek kullanıcı sayısı değil request-intensity vekilidir. Yerel tek-host sonucu genellenemez. Bu karar model eğitimi, LLM, GAT, SLO veya hedef servis değişikliği yetkisi vermez.
- Sonuç: D-031/032 uyumlu geçerli kontrol ve adaylarda 15-user request oranı `1,417334x`, mean CPU `35,890m`; 20-user oranı `1,907908x`, mean CPU `43,015m` oldu. İki aday request, SLO, pod, host ve telemetry kapılarını geçti fakat `<=25m` CPU kapısını geçmedi. Selector deterministik olarak `selected_users=null` üretti; eşikler değiştirilmedi ve conditional normal/fault planı aktive edilmedi.

## D-031 - Kapasite kanıtında pod snapshot ve tek CPU-serisi kapısı

- Durum: **Kabul edildi teknik geçerlilik düzeltmesi; yalnız yeni run ID'ler için**
- Karar: Kapasite assessment'ı measurement öncesi/sonrası 15 deployment pod UID ve restart snapshot'larını tam olarak saklar. CPU analyzer, kaydedilmiş recommendationservice pod adı için measurement'ın ilk ve son 30 saniyesinde örnek taşıyan tam olarak bir cAdvisor counter serisi ister; sıfır veya birden fazla seri fail-closed reddedilir.
- Gerekçe: `ob-capacity-20u-001` pod-stability false sonucunun bileşen snapshot'larını saklamadı; CPU analizi eski/kısa ve aktif serileri birleştirerek 89 interval ve yorumlanamaz p95 `0m` üretti. Run bu nedenle invalid kalır.
- Alternatifler: Boolean pod sonucuna güvenmek ve CPU serilerini toplamak bağımsız denetimi bozduğu için reddedildi. Eski run'ı yeni analyzer ile kabul etmek immutable kapanışı ihlal edeceği için reddedildi.
- Fayda: Lifecycle kararlılığı hangi bileşenin değiştiğine kadar denetlenebilir; stale-series contamination workload headroom kararını etkileyemez.
- Bedel ve sınırlılık: Yeni 20-user run gerekebilir; gerçek iki tam seri varsa otomatik birleştirilmez. D-030 user adayları, eşikler, SLO ve randomizasyon değişmez.

## D-032 - Kapasite runner'ında workload faz alanı uyumluluğu

- Durum: **Kabul edildi teknik uyumluluk düzeltmesi; yalnız yeni run ID için**
- Karar: Kapasite runner'ı aday profillerdeki `measurement_seconds` veya mevcut 10-user profildeki `normal_baseline_seconds` alanını tek internal measurement süresine normalleştirir; değer tam olarak `300` saniye değilse fail-closed durur. Warm-up, seed ve spawn-rate ayrı profil testinde sabitlenir.
- Gerekçe: `ob-capacity-10u-001`, 300 saniyelik warm-up sonrasında eşdeğer süre alanının farklı adı nedeniyle measurement başlamadan durdu.
- Alternatifler: Mevcut 10-user profilini geriye dönük yeniden adlandırmak receipt hash/provenance zincirini bozacağı için reddedildi. Süreyi varsaymak ise eksik profili sessizce kabul edeceği için reddedildi.
- Fayda: Tarihsel profil değişmeden aynı 300 saniyelik anlamsal sözleşme uygulanır.
- Bedel ve sınırlılık: Bir yeni 10-user run gerekir. D-030 eşikleri, süreleri ve sırası değişmez.

## D-033 - İkinci bilimsel workload ve prospektif CPU rezervi

- Durum: **Kabul edildi; kullanıcı onaylı ve ikinci-workload sonuçları görülmeden ön-kayıtlı**
- Karar: İkinci bilimsel workload `ob-second-15u-1r-v1` olur. Recommendationservice CPU limiti `200m`, low/medium/high talepleri `50/100/150m`, hedef, seed `1`, spawn rate `1/s`, workload davranışı, SLO, sampling ve lifecycle değişmez. Yeni seçim kuralı limitin `%5`i olan `10m` nominal rezervdir; `normal mean CPU <=40m`. `ob-capacity-15u-001` gözlemi `35,890m` ile bu yeni prospektif kuralı geçer. D-030'un `<=25m` sonucu ve `selected_users=null` kaydı geriye dönük değiştirilmez.
- Profil/provenance: Kapasite profili dataset-dışı olduğu için bilimsel run'larda yeniden kullanılmaz. Yeni workload'a özgü `cpu-recommendation-low-15u-v1`, `medium-15u-v1` ve `high-15u-v1` profilleri yalnız profil kimliği/workload bağını değiştirir; fault fiziği kaynak profillerle bağımsız testte eşit olmalıdır.
- Ön-kayıt: Önce `ob-cpu-15u-normal-001/002/003` tamamlanır. Sonra D-030 seed `20260810` sırası değişmeden `medium-2, low-2, high-1, high-2, low-1, medium-1` yürütülür. Invalid run silinmez; yeni benzersiz ID ile aynı koşullarda tamamlanır.
- Gerekçe: `P1-WORKLOAD-RESOURCE-BUDGET-001`, eski `1,30x` yoğunluk ve `<=25m` CPU kapılarının küçük bir adayla birlikte karşılanmasının beklenmediğini gösterdi. 15 user request yoğunluğunu `1,417334x` artırdı, normal SLO/pod/host/telemetry kapılarını geçti ve yeni teorik `%5` rezerv kuralının altında kaldı. Limit veya fault talebini değiştirmek workload dışında ikinci bir değişken yaratırdı.
- Alternatifler: High talebini azaltmak severity'yi workload'lar arasında farklılaştırdığı; CPU limitini artırmak deployment/fault fiziğini değiştirdiği; 20 user yalnız yaklaşık `10,044m` toplamsal kalan bütçe tahmini sunduğu; daha küçük aday eski iki kapının yapısal gerilimini çözmediği için seçilmedi.
- Fayda: İkinci workload tek-değişken karşılaştırmasını, severity eşleşmesini ve P3 challenge tasarımını korur; karar fault sonucu görülmeden mühürlenir.
- Bedel ve sınırlılık: `%5` rezerv yeni bir pilot tasarım kuralıdır ve D-030 sonuçlarından sonra şeffaf biçimde geliştirilmiştir. Ortalama CPU burst/p95 davranışını garanti etmez; high altında throttling artabilir. Her run fiziksel etki, SLO, throttling, pod, host, telemetry ve receipt kapılarından bağımsız geçmelidir. Karar model, LLM, GAT veya SLO değişikliği yetkisi vermez.

## D-034 - İkinci workload runtime ve metadata bağlama kapısı

- Durum: **Kabul edildi D-033'ün teknik geçerlilik uygulaması**
- Karar: Fault orchestrator workload profilini parametre olarak alır; profil ID/seed değerini dosyadan türetir ve fault profilinin workload bağıyla eşleştirir. Active-workload verifier, static kustomization ile canlı loadgenerator deployment/pod ortamındaki `USERS`, `RATE`, `WORKLOAD_PROFILE_ID` ve `WORKLOAD_RANDOM_SEED` değerlerinin tamamını doğrular. Fault metadata verifier yalnız sürümlü 10-user/15-user profil çiftlerini kabul eder ve çapraz bağlamı reddeder.
- Gerekçe: Önceki orchestrator ve verifier `ob-default-10u-1r-v1` değerine sabit bağlıydı; bu durum 15-user metadata üretimini engeller veya yanlış bağlam kabul edilirse provenance'ı bozar. YAML'ın doğru olması çalışan podun doğru profili kullandığını tek başına kanıtlamaz.
- Alternatifler: 15-user değerini yeni scriptte tekrar hard-code etmek yinelenen kaynak oluşturduğu; yalnız metadata alanına güvenmek canlı deployment'ı kanıtlamadığı; verifier'daki workload kontrolünü kaldırmak fail-open olduğu için reddedildi.
- Fayda: Workload kimliği versioned profile -> kustomization -> deployment -> pod -> scientific metadata -> receipt boyunca çapraz doğrulanabilir olur.
- Bedel ve sınırlılık: Static fixture canlı deployment kanıtı değildir; her run öncesi canlı kapı ayrıca geçmelidir. Bu karar workload, fault şiddeti, SLO, süre veya run sırasını değiştirmez ve normal-baseline orchestrator hazırlığını otomatik tamamlamaz.

## D-035 - İkinci workload bilimsel normal-baseline orchestrator'ı

- Durum: **Kabul edildi D-033/D-034 teknik yürütme uygulaması**
- Karar: `run-scientific-normal-baseline.ps1`, yalnız `ob-second-15u-1r-v1` için fault içermeyen 300 sn warm-up + 300 sn baseline lifecycle'ını; active run/workload, 15-pod continuity, immutable log/schema-v3 telemetry, normal SLO, host `0/0/0`, scientific metadata, final receipt ve offline verifier kapılarıyla fail-closed yürütür. Hata halinde kısmi kanıt korunur ve cluster durdurulur.
- Gerekçe: Kapasite runner'ı bilinçli olarak dataset-dışı karar kanıtı üretir; onu bilimsel normal baseline olarak kullanmak provenance ihlalidir. Manuel komut zinciri kapanış veya metadata adımının atlanması riskini artırır.
- Alternatifler: Kapasite artifact'ını yeniden etiketlemek immutable provenance nedeniyle; fault runner'ı `fault=none` ile kullanmak yanlış run_kind/fault metadata üreteceği için; yalnız operatör kontrol listesi ise mekanik kapıları garanti etmediği için reddedildi.
- Fayda: Üç normal run aynı kodlanmış lifecycle ve bağımsız verifier zinciriyle toplanır. Scriptte fault çağrısı bulunmadığı AST/metin testiyle sınanır.
- Bedel ve sınırlılık: Static/WhatIf testleri canlı deployment veya telemetry başarısını kanıtlamaz. D-033 `<=40m` seçim ölçütü yeni normal sonuçlarını post-hoc dışlama kuralı değildir; CPU raporlanır. Runner merge edilmeden run başlayamaz ve üç valid normal tamamlanmadan fault'a geçilemez.
- İlk canlı sonuç: `ob-cpu-15u-normal-001` fault olmadan bütün host/pod/log/schema-v3/metadata/final receipt ve bağımsız replay kapılarını geçti. Recommendationservice mean CPU `39,807m`, frozen-SLO manifestation null oldu. Bu ilk valid 15-user normaldir; D-033 eşiğini değiştirmez, tek başına tekrarlanabilirlik sağlamaz ve `002/003` tamamlanmadan fault yetkisi oluşturmaz.
- İkinci canlı sonuç: `ob-cpu-15u-normal-002` fault olmadan host `0/0/0`, pod ve raw/enriched/schema-v3 replay kapılarını geçti; fakat frozen latency SLO'sunda üç ardışık ihlal `2026-08-11T19:10:07.812Z` manifestation üretti. Run `invalid` ve dataset dışı korunur. Mean CPU `43,612m`, D-033 seçim eşiği post-hoc run dışlama kuralı olmadığı için dışlama gerekçesi değildir. Karar ve eşikler değişmez; geçerli blok `1/3` kalır ve replacement yeni benzersiz ID gerektirir.
- Üçüncü canlı sonuç: `ob-cpu-15u-normal-003` fault olmadan bütün host/pod/log/schema-v3/metadata/final receipt ve bağımsız replay kapılarını geçti. Frozen-SLO manifestation null, mean CPU `41,816m` oldu. D-033 seçim eşiği post-hoc dışlama kuralına çevrilmez; bu ikinci valid 15-user normaldir. Geçerli blok `2/3` olur ve `002` için yeni benzersiz replacement tamamlanmadan fault yetkisi oluşmaz.
- Replacement sonucu: `ob-cpu-15u-normal-004`, invalid `002` yerine aynı frozen koşullarda fault olmadan bütün host/pod/log/schema-v3/metadata/final receipt ve bağımsız replay kapılarını geçti. Manifestation null, mean CPU `22,585m` oldu. Geçerli normal seti `001/003/004`, blok `3/3` tamamlandı; `002` değiştirilmeden invalid kalır. Bu sonuç D-033'ün randomize fault serisi başlangıç kapısını açar fakat canonical run-ID/profil merge ve canlı preflight gereğini kaldırmaz.

## D-036 - İkinci-workload injector profil allowlist eşitlemesi

- Durum: **Kabul edildi; D-033/D-034 teknik uygulama düzeltmesi, akademik koşul değişikliği yok**
- Karar: `invoke-cpu-stress.ps1` allowlist'i, metadata verifier ile aynı ön-kayıtlı `cpu-recommendation-low-15u-v1`, `medium-15u-v1` ve `high-15u-v1` sözleşmelerini kabul eder. 15-user profillerinin target/minimum etki çiftleri sırasıyla `50/25m`, `100/50m`, `150/75m`; coverage `48`, ramp/steady `120/300 sn` olarak değişmeden kalır. Her üç profil gerçek injection oluşturmayan `-WhatIf` pozitif testinden, değiştirilmiş medium minimum-etki profili negatif testten geçmelidir.
- Gerekçe: `ob-cpu-15u-medium-002`, run-ID/workload ve 300+300 sn ön fazları geçtikten sonra worker başlamadan reddedildi. Injector yalnız 10-user profil kimliklerini tanırken metadata verifier 15-user profillerini kabul ediyordu; bu iki uygulama kapısı aynı akademik sözleşmeyi farklı temsil ediyordu.
- Alternatifler: 15-user run'da 10-user profil kimliği kullanmak provenance'ı yanlış göstereceği; injector profil denetimini kaldırmak fail-open davranış yaratacağı; `medium-002`yi düzeltme sonrası yeniden kullanmak immutable run-ID ilkesini ihlal edeceği için reddedildi.
- Fayda: Injector, metadata ve D-033 profil eş-fiziği tek sözleşmede hizalanır; yanlış fizik alanları yine fault başlamadan reddedilir.
- Bedel ve sınırlılık: `medium-002` invalid/incomplete ve dataset dışı kalır; fault uygulanmadığı için medium etkisi hakkında kanıt değildir. Düzeltme merge edilmeden yeni fault başlamaz; aynı randomize slot yeni `ob-cpu-15u-medium-003` ID ile tekrarlanır.

## D-037 - Uzun fault run dış yürütme timeout bütçesi

- Durum: **Kabul edildi operasyonel geçerlilik düzeltmesi; akademik lifecycle değişmez**
- Karar: 15-user fault runner çağrılarında dış komut timeout'u en az 60 dakika olur. Runner içindeki 300 sn warm-up, 300 sn baseline, 120 sn ramp, 300 sn steady ve 300 sn cooldown; fault profili, workload, seed, SLO, coverage, host ve receipt kapıları aynen kalır.
- Gerekçe: `ob-cpu-15u-medium-003` full lifecycle/cooldown'u tamamladı; 22 dakikalık ölçümün ardından schema-v3 export/doğrulama büyük arşiv üzerinde devam ederken dış 40 dakikalık sınır runner'ı scientific metadata/final receipt öncesinde sonlandırdı. Offline telemetry replay tek başına `475,2 sn` sürdü.
- Alternatifler: Lifecycle veya telemetry kapsamını kısaltmak bilimsel sözleşmeyi değiştireceği; incomplete run'ı offline analizle retroaktif kapatmak pod-after provenance ve receipt eksikliğini gizleyeceği; aynı ID'yi kullanmak immutability ilkesini ihlal edeceği için reddedildi.
- Fayda: Bilimsel ölçüm değişmeden kapanış/export/hash zincirine yeterli operasyonel süre verilir.
- Bedel ve sınırlılık: Daha uzun bekleme süresi vardır; timeout artışı başarı garantisi değildir. `medium-003` invalid/incomplete kalır ve aynı randomize slot yeni `ob-cpu-15u-medium-004` ile tamamlanır.
- Uygulama sonucu: `ob-cpu-15u-medium-004`, 65 dakikalık dış bütçe içinde `43,7` dakikada tamamlandı; lifecycle değiştirilmeden coverage `59/59`, fiziksel CPU farkı `+94,454m`, host `0/0/0`, manifestation null ve bütün final receipt/offline replay kapıları geçti. Böylece operasyonel timeout düzeltmesi doğrulandı ve ilk randomize 15-user fault slotu geçerli kapandı; sonuç tek başına medium tekrarlanabilirliği veya model başarısı iddiası değildir.
- Sonraki operasyonel kayıt: `ob-cpu-15u-low-002`, Minikube hazır olmadığı için ilk active run-ID kapısında fault öncesi `invalid/incomplete` kapandı. D-033'ün workload, seed, low profili, lifecycle, SLO ve eşikleri değişmez; ID yeniden kullanılmaz ve cluster readiness sonrası aynı ikinci slot yeni `ob-cpu-15u-low-003` ile tamamlanır.
- Sonraki operasyonel kayıt: `ob-cpu-15u-low-003`, active run-ID/workload ve 300+300 sn ön evreleri geçti; bounded worker exec anında `server` container bulunamadığı için fault öncesi `invalid/incomplete` kapandı. Host farkı `0/0/0` idi. D-033 koşulları değişmez; yeni replacement öncesi hedef pod/container restart-stability süresi ve exec-yarışı politikasına ilişkin açık karar gerekir.

## D-038 - Fault hedefi pod/container stabilite kapısı

- Durum: **Kabul edildi operasyonel geçerlilik düzeltmesi; fault fiziği ve bilimsel lifecycle değişmez**
- Karar: 15-user fault run'larında hedef pod, warm-up öncesinde 5 saniyelik cadence ile 120 saniye gözlenir. Her gözlemde tek hedef pod, `Ready` durumu, beklenen `server` container'ı, pod UID, container ID ve restart sayısı aynı olmalıdır. Worker exec'ten hemen önce canlı kimlik mühürlü final snapshot ile tekrar karşılaştırılır. Farkta otomatik retry yapılmaz; run fault öncesi fail-closed kapanır. Kanıt read-only saklanır, SHA-256 değeri injector execution evidence'a bağlanır.
- Gerekçe: `ob-cpu-15u-low-003` Kubernetes deployment Available ve pod `1/1` iken, recommendationservice kısa süre önce dört restart yaşamıştı; worker exec anında `server` container bulunamadı. Mevcut readiness kapısı yeni restart etmiş container'ın injection anında kararlı olduğunu kanıtlamadı.
- Alternatifler: Kör otomatik exec retry injection başlangıcını belirsizleştireceği; yalnız tek anlık Ready kontrolü aynı yarışı sürdüreceği; stabilite beklemesini baseline sonrasına koymak lifecycle'a yeni boşluk ekleyeceği için reddedildi. Warm-up öncesi pencere ve worker öncesi aynı-kimlik kontrolü seçildi.
- Fayda: Fault hedefi adıyla birlikte gerçek pod/container örneğine bağlanır; warm-up/baseline sırasında restart olursa injection başlamadan reddedilir ve zaman çizelgesi değişmez.
- Bedel ve sınırlılık: Her run'a 120 saniye hazırlık ekler; geçici restartlar daha fazla invalid girişim üretebilir. Kapı altyapının gelecekte kararlı kalacağını garanti etmez ve worker başladıktan sonraki pod/host/fiziksel-etki/final receipt kapılarını kaldırmaz.
- Replacement: Aynı D-033 low koşulları yeni benzersiz `ob-cpu-15u-low-004` ile tamamlanır; D-038 ve run-ID bağı canonical merge edilmeden fault başlamaz.
- Uygulama sonucu: `ob-cpu-15u-low-004`, 25 D-038 gözlemi ve restart `0` ile hedef kimliğini korudu; coverage `59/59`, fiziksel CPU farkı `+49,153m`, host `0/0/0`, manifestation null ve bütün receipt/offline replay kapıları geçti. İkinci randomize slot geçerli kapandı; sonuç tek başına low tekrarlanabilirliği veya model başarısı iddiası değildir.
- Randomize high uygulama sonucu: `ob-cpu-15u-high-001`, 25 D-038 gözlemi/restart `0`, coverage `59/58`, fiziksel CPU farkı `+135,160m`, throttling `99,790m`, host `0/0/0`, manifestation null ve bütün receipt/offline replay kapılarıyla geçerli kapandı. Üçüncü randomize slot tamamlandı; tek run high tekrarlanabilirliği veya model başarısı iddiası değildir.
- İkinci randomize high sonucu: `ob-cpu-15u-high-002`, 25 D-038 gözlemi/restart `0`, coverage `59/59`, fiziksel CPU farkı `+145,710m`, throttling `137,848m`, host `0/0/0`, manifestation null ve bütün receipt/offline replay kapılarıyla geçerli kapandı. Fault bloğu `4/6` oldu; iki high run yalnız betimsel tekrar sağlar, blok tamamlanmadan nihai varyans veya model iddiası yapılmaz.
- İkinci randomize low sonucu: `ob-cpu-15u-low-001`, 25 D-038 gözlemi ve sabit restart `1`, coverage `59/59`, fiziksel CPU farkı `+53,044m`, throttling `77,737m`, host `0/0/0`, manifestation null ve bütün receipt/offline replay kapılarıyla geçerli kapandı. Fault bloğu `5/6` oldu; iki low run yalnız betimsel tekrar sağlar. Son `medium-001` ve blok kapanış denetimi tamamlanmadan nihai varyans veya model iddiası yapılmaz.
- Son randomize medium girişimi: `ob-cpu-15u-medium-001`, D-038 25 gözlem/sabit restart `3`, coverage `60/59`, fiziksel CPU farkı `+100,390m`, host `0/0/0`, manifestation null ve bağımsız raw/enriched/schema-v3 replay kapılarını tanısal olarak geçti. Canonical warm-up UTC süresi `299,9970699 sn` ile frozen 300 saniye kapısından `0,0029301 sn` kısa olduğu için metadata verifier `warmup_too_short` dedi ve final receipt oluşmadı. Run `invalid/incomplete`, dataset dışı ve aynı ID kullanılamaz; ön-finalization `valid_run=true` alanı receipt başarısızlığını geçersiz kılamaz. Eşikler gevşetilmez; geçerli fault bloğu `5/6` kalır ve replacement, metodoloji veya sonraki aşama kararı otomatik verilmez.

## D-039 - Minimum faz süresi deadline kapısı ve medium replacement ön-kaydı

- Durum: **Kabul edildi operasyonel geçerlilik düzeltmesi; bilimsel lifecycle ve eşikler değişmez**
- Karar: Runner'ın warm-up, normal baseline ve cooldown fazları, kaydedilmiş başlangıç UTC'sinden hesaplanan minimum 300 saniyelik deadline görülmeden bitiş UTC'si üretmez. `Start-Sleep 300` tek başına süre kanıtı sayılmaz. Invalid `ob-cpu-15u-medium-001` yerine aynı `ob-second-15u-1r-v1`, seed `1`, `cpu-recommendation-medium-15u-v1`, D-038, SLO, coverage ve 300/300/120/300/300 lifecycle ile yeni benzersiz `ob-cpu-15u-medium-005` ön-kaydedilir.
- Gerekçe: `ob-cpu-15u-medium-001` bütün fiziksel-etki/host/pod/telemetry kapılarını tanısal olarak geçti; fakat warm-up UTC farkı `299,9970699 sn` oldu ve frozen `>=300 sn` metadata kapısı doğru biçimde reddetti. PowerShell sleep dönüşü ile hemen sonraki UTC örneklemesi minimum süreyi garanti etmedi.
- Alternatifler: Verifier'a tolerans eklemek sonuç görüldükten sonra eşiği gevşeteceği; `medium-001`i retroaktif finalize etmek immutable receipt zincirini ihlal edeceği; yalnız sleep süresini keyfi artırmak kaydedilmiş başlangıç UTC'sine bağlı açık bir garanti vermeyeceği için reddedildi. Başlangıç UTC'sine bağlı deadline seçildi.
- Fayda: Mevcut minimum 300 saniye sözleşmesi uygulanabilir ve bağımsız test edilebilir hale gelir; erken scheduler dönüşü geçerli veri görünümü yaratamaz.
- Bedel ve sınırlılık: Fazlar scheduler ve saat davranışına göre birkaç milisaniye veya daha fazla uzayabilir; host UTC geriye giderse bekleme uzar. Bu kapı başarı garantisi değildir ve diğer bilimsel/operasyonel kapıları kaldırmaz.
- Merge kapısı: D-039 kodu, testi, mimari kaydı ve `ob-cpu-15u-medium-005` run-ID bağı canonical `main` üzerine merge edilmeden replacement fault başlatılmaz.
- Uygulama sonucu: `ob-cpu-15u-medium-005`, D-038 25 gözlem/sabit restart `1` ve D-039 warm-up/baseline/cooldown `300,0175/300,0160/300,0119 sn` ile minimum süre kapılarını geçti. Coverage `59/59`, fiziksel CPU farkı `+93,519m`, throttling `69,644m`, host `0/0/0`, manifestation null ve bütün raw/enriched/schema-v3/metadata/final receipt/offline replay kapıları geçti. Run geçerli, bilimsel run sayısı `21` ve fault bloğu `6/6` olur.
- Fault blok kapanış değerlendirmesi: İki geçerli low/medium/high run'ın fiziksel CPU artışı ortalamaları `51,098/93,987/140,435m`; sample SD `2,751/0,661/7,460m`; CV `%5,384/%0,704/%5,312`. Altı run'ın tamamında manifestation null'dır. Bu severity ile artan fiziksel actuation ve severity-içi betimsel tekrar kanıtıdır; pozitif failure manifestation, pre-failure tahmin, model başarısı veya sonraki metodoloji aşamasına otomatik geçiş kararı değildir.

## D-040 - CPU stress'in RCA-only korunması ve network-delay tasarım kapısı

- Durum: **Kabul edildi; kullanıcı onayıyla akademik yön kararı**
- Karar: P1'de geçerli fault manifestation `0/15` üreten CPU stress, mevcut immutable
  kanıtı ve etiketleri değiştirilmeden erken-tahmin sınıfından çıkarılır ve RCA-only
  fault sınıfı olarak korunur. Sonraki erken-tahmin adayı D-004 ile uyumlu kademeli
  network delay'dir. Önce `P2-NETWORK-DELAY-DESIGN-001` karar-desteği/tooling kapısı
  tamamlanır; bu aşama hedef edge, injector yöntemi, delay severity/rampı, SLO,
  bilimsel run ID veya fault yürütmesi yetkilendirmez.
- Gerekçe: İki workload ve üç severity fiziksel CPU actuation'ını tekrarladı; ancak
  sıfır pozitif manifestation/lead-time örneğiyle proactive sınıflandırma ve
  event-based baseline tanımlanamaz. Kademeli network delay literatür ve D-004'te
  önceden adaydır ve injection başlangıcından ayrı kullanıcı etkisi üretme hipotezi
  prospektif sınanabilir.
- Alternatifler: CPU hedef/severity/SLO'sunu sonuç sonrası yeniden ayarlamak post-hoc
  uyarlama riski nedeniyle seçilmedi. Aynı CPU koşularını artırmak fiziksel varyansı
  daraltabilse de sıfır-event sorununu çözme garantisi vermediği için sonraki ana yol
  yapılmadı. Pod kill doğal öncül sinyali olmayan ani RCA kontrolü olduğundan erken
  tahmin adayı seçilmedi.
- Fayda: Negatif CPU sonucu bozulmadan korunur; yeni prediction hipotezi ayrı fault
  sınıfı, ayrı ön-kayıt ve ayrı geçerlilik kapılarıyla falsifiye edilebilir olur.
- Bedel ve sınırlılık: Network delay yeni privilege/izolasyon, cleanup ve fiziksel
  etki kanıtı gerektirir. Mevcut pod güvenlik bağlamı `NET_ADMIN` sağlamaz; `netem`,
  açık proxy ve service-mesh seçenekleri tooling aşamasında karşılaştırılmadan hedef
  veya injector seçilemez.
- Merge/yürütme sınırı: `P2-NETWORK-DELAY-DESIGN-001` çıktıları ve daha sonra ayrı
  bilimsel ön-kayıt canonical `main` üzerine merge edilmeden; temiz host/cluster ve
  açık yürütme onayı alınmadan network delay fault başlatılmaz. Model, LLM ve GAT
  çalıştırılmaz.

## D-041 - Network-delay hedef edge, injector ve prospektif ölçüm sözleşmesi

- Durum: **Kabul edildi; P2 tasarım/tooling kapısı tamamlandı, scientific run yetkisiz**
- Karar: İlk kademeli network-delay adayı yalnız
  `recommendationservice -> productcatalogservice` yönüdür. İzolasyon,
  recommendationservice podunda ayrıcalıksız ve digest-pinned Toxiproxy sidecar ile
  yalnız `PRODUCT_CATALOG_SERVICE_ADDR` üzerinden yapılır. Tasarım hedefi `750 ms`
  downstream latency, `0 ms` jitter, 10 saniyelik ramp adımı ve
  `300/300/120/300/300` lifecycle'dır. Fiziksel kabul, baseline/steady fazlarının
  her birinde en az 48 dolu hedef-edge penceresi ve steady-baseline median caller
  client-span latency farkı `>=500 ms` gerektirir. İlk semptom hedef-edge window-p95
  `>116,942 ms` iki ardışık pencere; manifestation ürün-detay window-p95
  `>594,664 ms` veya global error rate `>0` üç ardışık penceredir.
- Gerekçe: Edge altı geçerli normal run'ın 6/6'sında, iki workload'ta, 3.872 span ve
  en az `%98` pencere coverage'ıyla gözlendi. İlk-semptom eşiği hedef-edge normal
  window-p95 p99'undan; manifestation eşiği ürün-detay normal window-p95 p99'undan
  fault verisi kullanılmadan alındı. Her iki normal replay de yanlış olay üretmedi.
- Alternatifler: `frontend -> productcatalogservice` daha yoğundu fakat doğrudan
  ürün rotasıyla fault etkisini karıştırma ve daha geniş kullanıcı-yolu etkisi
  taşıdı. `tc netem`, mevcut pod sınırında `NET_ADMIN` gerektirdiği; service mesh
  yeni altyapı ve karıştırıcı değişken eklediği için seçilmedi. Açık sidecar proxy,
  edge'e özgü adresleme ile API tabanlı temizleme kanıtını birlikte sağladı.
- Fayda: Injector komut başarısı, ölçülmüş fiziksel etki, ilk semptom ve failure
  manifestation ayrı ve falsifiye edilebilir kapılar olarak kalır; residual toxic
  API geri okumasıyla fail-closed reddedilir.
- Bedel ve sınırlılık: Proxy rollout'u ve kendi overhead'i yeni karıştırıcıdır;
  scientific run öncesi fault içermeyen canlı overlay kontrolünde ölçülmelidir.
  `750 ms` yapılandırma ölçülmüş etki değildir ve `>=500 ms` kapısını garanti etmez.
- Merge/yürütme sınırı: Tasarım çıktıları canonical `main` üzerine merge edilmeden
  canlı overlay kapısı açılmaz. Bu kapı geçmeden benzersiz scientific run ID ve fault
  ön-kaydı oluşturulmaz. Mevcut profilde `scientific_run_authorized=false` ve run ID
  null'dır; model, LLM ve GAT çalıştırılmaz.

## D-042 - No-toxic canlı proxy compatibility kapısının geçmesi

- Durum: **Kabul edildi; operasyonel compatibility gate geçerli, scientific fault yetkisiz**
- Karar: `P2-NETWORK-DELAY-PROXY-LIVE-001`, 15-user workload altında D-041
  Toxiproxy sidecar'ının canlı no-toxic compatibility kanıtı olarak kabul edilir.
  Ölçülen hedef-edge median overhead `+0,3415 ms`, sonuçtan önce dondurulan `<=5 ms`
  sınırının altındadır; base/proxy coverage `60/60`, proxy SLO manifestation yok,
  ölçüm-içi pod sürekliliği ve host/rollback/telemetry/final-receipt kapıları geçmiştir.
- Gerekçe: API'de `toxics=[]` tek başına yeterli değildir. Aynı run-ID ve workload
  altında paired base/proxy trace ölçümü, schema-v3 archive, full-pod snapshot,
  rollback ve offline hash replay'i proxy'nin kendi etkisini bağımsız sınadı.
- Alternatifler: Proxy'yi ilk scientific fault run'ında doğrulamak overhead ile fault
  etkisini karıştıracağı için reddedildi. Yalnız smoke/API testi ölçülmüş kullanıcı
  yolu maliyeti vermediği için yeterli sayılmadı. İki workload'u bu tooling kapısında
  yeniden çalıştırmak, edge'in iki-workload coverage'ı D-041'de zaten sağlandığından
  ek rollout/zaman karıştırıcısına karşı seçilmedi; yüksek yükteki 15-user kontrolü
  kullanıldı.
- Fayda: Ayrıcalıksız edge-izole proxy mimarisinin canlı uygulanabilirliği ve temiz
  geri alınabilirliği, network fault gözlenmeden falsifiye edildi.
- Bedel ve sınırlılık: Base her zaman proxy'den önce geldiği için aynı-host zaman
  drift'i tamamen elenmez; tek compatibility gate population-level overhead kanıtı
  değildir. `+0,3415 ms`, gelecekteki `750 ms` toxic'in ölçülmüş fiziksel etkisi
  veya failure manifestation garantisi değildir.
- Merge/yürütme sınırı: Bu sonuç canonical `main` üzerine merge edilmeden ayrı
  scientific network-delay ön-kaydı hazırlanmaz. Merge sonrasında bile benzersiz
  scientific run ID, host/cluster/run-ID kapıları ve açık kullanıcı yürütme onayı
  olmadan fault başlatılmaz. Model, LLM ve GAT çalıştırılmaz.

## D-043 - İlk scientific network-delay run'ının prospektif ön-kaydı

- Durum: **Kabul edildi; ön-kayıt/tooling tamamlandı, fault yürütmesi yetkisiz**
- Karar: İlk aday `ob-netdelay-15u-001`, `ob-second-15u-1r-v1` workload'u ve yalnız
  `recommendationservice -> productcatalogservice` downstream edge'i için bağlanır.
  Toxiproxy toxic'i 120 saniyede 12 adet 10 saniyelik adımla `0 -> 750 ms` çıkar;
  jitter `0`, toxicity `1`; lifecycle `300/300/120/300/300`dür. Fiziksel etki,
  baseline ve steady'de en az 48 dolu pencere ve median fark `>=500 ms` olmadan
  kabul edilmez. D-041 first-symptom ve SLO eşikleri değiştirilmez.
- Gerekçe: D-042 aynı 15-user workload'ta proxy overhead/continuity kapısını geçti;
  aynı workload'u kullanmak ilk toxic run'da yeni bir yük karıştırıcısı eklemez.
  Deterministik ramp ve ayrı API geri okumaları injection komutu ile ölçülen etkiyi
  birbirinden ayırır.
- Alternatifler: İlk run'da 10-user'a dönmek yeni bir workload karşılaştırması;
  tek adımda 750 ms uygulamak gelişen semptom hipotezini zayıflatacağı; sonucu
  gördükten sonra ramp/eşik ayarlamak post-hoc olacağı için seçilmedi.
- Fayda: Run kimliği, lifecycle, etki/coverage, cleanup ve invalid-preservation
  koşulları sonuç görülmeden bağımsız doğrulanabilir ve falsifiye edilebilir olur.
- Bedel ve sınırlılık: Tek run tekrar kanıtı değildir; yapılandırılmış 750 ms ölçülmüş
  etkiyi veya manifestation'ı garanti etmez. Proxy rollout'u canlı kapılarda tekrar
  doğrulanır.
- Merge/yürütme sınırı: Bu profil ve runner canonical `main` üzerine merge edilse
  dahi fault başlamaz. Ayrı açık kullanıcı onayı ile fresh Git/host/Docker/Minikube,
  deployment/workload/run-ID/Prometheus/collector/proxy/target-stability kapılarının
  tamamı geçmelidir. Model, LLM ve GAT çalıştırılmaz.
- Uygulama sonucu: `ob-netdelay-15u-001` fresh kapılar, warmup, baseline ve 120,094
  saniyelik rampı geçti; ancak PowerShell 7 JSON DateTime dönüşümü steady başlangıç
  UTC'sini locale stringe çevirdi ve canonical-`Z` guard fail-closed reddetti.
  Steady/cooldown tamamlanmadığından run invalid/incomplete; effect/manifestation
  değerlendirilmedi. Emergency cleanup/rollback, host `0/0/0`, sealed telemetry ve
  invalid offline receipt geçti. ID yeniden kullanılmaz, eşikler değişmez.

## D-044 - Network-delay UTC type-boundary koruması ve değişmeyen replacement

- Durum: **Kabul edildi; tooling düzeltmesi ve replacement ön-kaydı, fault yetkisiz**
- Karar: JSON'dan okunan lifecycle UTC değerleri string varsayılmayacak; PowerShell
  7 `System.DateTime`, `DateTimeOffset` ve canonical `Z` stringleri tek bir helper ile
  invariant canonical `Z` biçimine çevrilecek, locale stringler reddedilecektir.
  Replacement `ob-netdelay-15u-002` olur; workload, target, ramp, lifecycle,
  etki/coverage, first-symptom ve manifestation eşikleri D-043 ile aynıdır.
- Gerekçe: `ob-netdelay-15u-001` ramp kanıtında geçerli `Z` UTC bulunduğu halde
  `ConvertFrom-Json` type conversion sonrası `[string]` locale gösterimi üretti.
  Guard'ın gevşetilmesi yerine type boundary açık ve regression-testli yapılır.
- Alternatifler: PowerShell 5.1'e zorlamak runtime bağımlılığını gizleyeceği;
  canonical-`Z` guard'ı kaldırmak belirsiz UTC kabul edeceği; invalid ID'yi yeniden
  kullanmak provenance zincirini ihlal edeceği için reddedildi.
- Fayda: Bilimsel koşullar değişmeden platformlar arası JSON UTC davranışı fail-closed
  ve bağımsız test edilebilir olur.
- Bedel ve sınırlılık: Helper yalnız temsil/binding kusurunu çözer; yeni run'ın
  fiziksel etki, lifecycle veya manifestation geçerliliğini garanti etmez.
- Merge/yürütme sınırı: Düzeltme ve `ob-netdelay-15u-002` bağı canonical `main`e
  merge edilmeden ve kullanıcı ayrıca onay vermeden fault başlatılmaz.
- Uygulama sonucu: `ob-netdelay-15u-002` D-044 UTC sınırını ve tam lifecycle'ı
  geçti; `+751,402 ms` ölçülmüş etki ile latency manifestation üretti. Ancak zorunlu
  generic final receipt, CPU-specific `severity` varsayımı nedeniyle başarısız oldu.
  Bu operasyonel kapı run'ı invalid yapar; pozitif bulgular candidate evidence olarak
  korunur fakat dataset/modeling örneği değildir. ID tekrar kullanılmaz.

## D-045 - Fault-class-aware receipt ve değişmeyen ikinci replacement

- Durum: **Kabul edildi; tooling düzeltmesi ve replacement ön-kaydı, fault yetkisiz**
- Karar: Genel metadata yönlendiricisi `cpu_stress` ve `network_delay` sınıflarını
  açık verifier sözleşmelerine ayırır. Invalid receipt v2, Git satır-sonu dönüşümünden
  bağımsız canonical-JSON SHA-256 kullanır; read-only özniteliği yalnız best-effort
  çalışma-anı sertleştirmesidir. Replacement `ob-netdelay-15u-003` olur ve D-043
  bilimsel koşullarının hiçbiri değişmez.
- Gerekçe: `002`nin tek başarısız kapısı ağ metadata’sının CPU `severity` alanına
  yönlendirilmesiydi. Byte-level JSON hash ve Windows read-only özniteliği Git
  checkout sonrasında taşınabilir bir bütünlük iddiası sağlayamadı.
- Alternatifler: Network metadata’ya sahte `severity` eklemek şema anlamını bozacağı;
  CPU verifier’ını gevşetmek fail-closed sınırını zayıflatacağı; `002`yi yeniden
  kullanmak immutable provenance’ı ihlal edeceği için reddedildi.
- Fayda: Her fault sınıfı kendi fiziksel-etki sözleşmesiyle doğrulanır ve invalid
  receipt farklı checkout satır sonlarında aynı içerik hash’ini üretir.
- Bedel ve sınırlılık: Canonical JSON hash dosya biçimindeki zararsız whitespace
  farklarını bilerek soyutlar; semantik içeriği korur. Yeni run yine bütün fresh
  runtime, lifecycle, telemetry, host ve receipt kapılarını bağımsız geçmelidir.
- Merge/yürütme sınırı: Tooling ve `003` ön-kaydı canonical `main`e merge edilmeden,
  kullanıcı ayrıca onay vermeden ve fresh kapılar geçmeden fault başlatılmaz.
- Uygulama sonucu: `ob-netdelay-15u-003` base deployment, active run-ID/workload ve
  statik overlay kapılarını geçti; rollout sonrası canlı selector birden fazla pod
  gördüğü için `live_proxy_pod_count_mismatch` ile warmup/fault öncesi durdu. Rollback,
  host `0/0/0` ve invalid-preflight receipt geçti. Run invalid/incomplete ve modeling
  dışıdır; ID kullanılamaz. D-043 eşikleri değiştirilmez.

## D-046 - Bounded tek-proxy-pod convergence ve değişmeyen replacement

- Durum: **Kabul edildi; tooling düzeltmesi ve replacement ön-kaydı, fault yetkisiz**
- Karar: Proxy rollout sonrasında selector kümesi en çok `120 sn`, `5 sn` cadence ile
  tam bir pod'a yakınsamalı; pod Ready, `server` ve `network-delay-proxy` container'ları
  Ready olmalıdır. Timeout fail-closed'dur. Exception yolunda cluster stop sonrası
  host-after snapshot ve delta zorunlu yazılır. Replacement `ob-netdelay-15u-004`
  olur; D-043 bilimsel koşulları değişmez.
- Gerekçe: Kubernetes rollout tamamlanması eski pod nesnesinin API listesinden aynı
  anda silindiğini garanti etmez. `003` bu termination penceresinde doğru biçimde
  durdu; ölçüm başlamadan bounded convergence beklemek transient rollout durumunu
  bilimsel pod-lifecycle ile karıştırmaz.
- Alternatifler: Pod-count kapısını kaldırmak lifecycle belirsizliği yaratacağı;
  eski pod'u zorla silmek ortamı operatör müdahalesiyle değiştireceği; aynı ID'yi
  tekrar kullanmak provenance'ı ihlal edeceği için reddedildi.
- Fayda: Fault öncesi canlı proxy sözleşmesi tek Ready pod üzerinde deterministik ve
  fixture ile falsifiye edilebilir olur; preflight failure da host delta ile kapanır.
- Bedel ve sınırlılık: Her rollout en çok iki dakika ek bekleme getirebilir; timeout
  yeni run'ı invalid yapar. Bu düzeltme fiziksel etki veya manifestation garantilemez.
- Merge/yürütme sınırı: `004` canonical merge, ayrı açık onay ve fresh kapılar olmadan
  çalıştırılmaz.
- Uygulama sonucu: `ob-netdelay-15u-004` 22 bounded gözlemde pod sayısını `2 -> 1`
  yakınsattı fakat birleşik Ready `0/22` kaldı ve warmup/fault öncesi
  `live_proxy_single_ready_pod_timeout` ile durdu. Rollback, host `0/0/0` ve invalid
  receipt geçti. Run invalid/incomplete, modeling dışı ve ID kullanılamaz; timeout
  sonuçtan sonra değiştirilmez.

## D-047 - Readiness kanıt çözünürlüğü ve değişmeyen replacement

- Durum: **Kabul edildi; tanı kapanışı, observability düzeltmesi ve replacement ön-kaydı; fault yetkisiz**
- Karar: `120 sn / 5 sn` tek-Ready-pod kapısı ve bütün D-043 bilimsel eşikleri
  değiştirilmez. Convergence kanıtı her gözlemde pod UID/deletion timestamp/phase/
  conditions ile container ready/started/restart/state/last-state alanlarını saklar.
  Yeni benzersiz replacement `ob-netdelay-15u-005` olur.
- Gerekçe: Tamamlanan faultsuz `readiness-003`, proxy'yi `33/33` Ready ve `0` restart,
  server'ı `30/33` Ready ve `1` restart gösterdi; tek all-Ready pod `16,616` saniyede
  oluştu. `004`teki birleşik boolean kesin bileşeni ayırmadığından yeniden failure
  halinde falsifiye edilebilir ayrıntı gerekir.
- Alternatifler: Timeout/probe eşiklerini sonuçtan sonra değiştirmek kriter kaymasına;
  `004`ü yeniden kullanmak provenance ihlaline; ayrıntısız tekrar aynı bilgi kaybına
  yol açacağı için reddedildi.
- Fayda: Geçerse aynı dondurulmuş kapı korunur; kalırsa failure pod, condition veya
  container düzeyinde açıklanabilir ve bağımsız yeniden değerlendirilebilir.
- Bedel ve sınırlılık: Convergence JSON'u büyür. Tanı `004`ün kesin retrospective kök
  nedenini kanıtlamaz ve replacement'ın geçerli olacağını garanti etmez.
- Merge/yürütme sınırı: `005` canonical merge, ayrıca açık onay ve fresh runtime
  kapıları olmadan çalıştırılmaz; bu karar fault/model/LLM/GAT yetkisi vermez.
- Uygulama sonucu: `005` 22 gözlemde Ready `0/22` ile aynı bounded kapıda durdu.
  Ayrıntılı kanıt proxy'yi `22/22` Ready/0 restart, yeni server'ı `1/22` Ready ve
  restart `0 -> 4`, final CrashLoopBackOff, son termination exit `137`/Error olarak
  ayırdı. Warmup/fault başlamadı; rollback, host `0/0/0` ve invalid receipt geçti.
  Exit 137 kesin OOM/kök neden kanıtı değildir; run invalid ve ID kullanılamaz.

## D-048 - Host olaylarını System RecordId sınırıyla ölçme ve değişmeyen O-019 tekrarı

- Durum: **Kabul edildi teknik fail-closed düzeltmesi ve faultsuz tanı ön-kaydı**
- Karar: Host-health farkı, dairesel Windows System günlüğündeki provider toplam
  sayılarının çıkarılmasıyla değil, run başlangıcındaki en yüksek `RecordId` sınırından
  sonra oluşan WHEA 17, Kernel-Power 41 ve bugcheck 1001 olay kimlikleriyle ölçülür.
  Kapanış RecordId başlangıçtan küçükse log clear/reset şüphesiyle kapı başarısız olur.
  Değişmeyen 180/5 saniyelik no-toxic ölçüm `ob-network-probe-resource-002` olarak
  prospektif ön-kaydedilir.
- Gerekçe: System log `Circular` ve boyut sınırındadır; eski kayıtların retention ile
  düşmesi `001`de WHEA toplamını `881 -> 879` yaparak yeni olay farkını matematiksel
  olarak anlamsızlaştırdı. RecordId sınırı yeni olay kimliğini doğrudan kanıtlar.
- Alternatifler: Toplam sayımı sürdürmek retention'a duyarlı olduğu için; yalnız UTC
  zaman filtresi saat düzeltmelerine duyarlı olduğu için reddedildi. Logu büyütmek veya
  temizlemek host durumunu değiştirip tarihsel kanıtı etkileyebileceği için seçilmedi.
- Fayda: Yeni host olayları retention'dan bağımsız, tek tek doğrulanabilir ve log
  sıfırlaması fail-closed görünür olur.
- Bedel ve sınırlılık: RecordId yalnız aynı System log nesnesi içinde anlamlıdır;
  sıfırlama halinde run geçerli sayılamaz. Bu karar probe/resource koşullarını,
  scientific threshold'ları veya network-delay replacement yetkisini değiştirmez.

## D-049 - O-019 tanı kapanışı ve replacement tasarımının ayrılması

- Durum: **Kabul edildi; geçerli no-fault diagnostic sonucu**
- Karar: `ob-network-probe-resource-002`, bütün ön-kayıtlı host, lifecycle, coverage,
  rollback ve offline verification kapıları geçtiği için tamamlanmış geçerli diagnostic
  olarak korunur. Beş liveness kill ile `363/363` CFS throttled-period ve `+21,271 sn`
  CPU pressure'ın eşzamanlılığı, CPU quota throttling/pressure'ı güçlü yakın mekanizma
  olarak destekler; OOM/memory/node pressure desteklenmez. Resource/probe replacement
  ayarı bu sonuçtan otomatik türetilmez ve ayrı tasarım kararı gerektirir.
- Gerekçe: `001`de eksik olan restart olayı ve geçerli host kanıtı aynı pencerede
  sağlandı. Bununla birlikte diagnostic gözlemseldir ve tek nihai kök neden ya da
  belirli bir resource artışının bilimsel üstünlüğünü kanıtlamaz.
- Alternatifler: Exit 137'yi OOM saymak kernel/container kanıtıyla desteklenmediği;
  doğrudan CPU limitini artırmak yeni koşulu sonuç commit'inde sessizce belirleyeceği;
  liveness threshold'u gevşetmek semptomu ölçüm mekanizmasıyla karıştıracağı için
  reddedildi.
- Fayda: O-019 kanıta dayalı kapanır, scientific network-delay replacement ile
  altyapı resource/probe tasarımı birbirine karıştırılmaz.
- Bedel ve sınırlılık: Ek bir tasarım/compatibility aşaması gerekir; CPU throttling'in
  uygulama içi nihai kaynağı ve alternatif runtime/scheduling etkileri açık kalabilir.

## D-050 - Network-delay server resource-first compatibility tasarımı

- Durum: **Kabul edildi; ayrı no-fault tasarım/ön-kayıt, henüz yürütülmedi**
- Karar: D-049 sonrası ilk compatibility adayı yalnız recommendationservice server
  CPU limitini `200m -> 500m` yapar. CPU request `100m`, memory `220/450Mi`, image,
  workload, proxy, probe ve security sözleşmeleri değişmez. Benzersiz
  `ob-network-resource-compat-001`, 120/5 saniye stability ardından 180/5 saniye
  no-toxic ölçümle yürütülür. Geçiş için iki container `%100` Ready/restart `0`, 13/13
  cAdvisor türü/en az 175 saniye coverage, throttled-period fraction `<0,50`, CPU
  pressure waiting `<10,635359 sn`, memory/node/host/rollback/seal kapıları gerekir.
- Gerekçe: `002`de 200m kota altında maksimum sample rate `499,307m`, throttled
  period `363/363` ve pressure `21,270718 sn` ile beş liveness kill eşzamanlıydı.
  `500m` gözlenen burst'ü kapsayan en dar yuvarlak adaydır; iki resource metriğinde
  prospektif yarı-azalma koşulu hipotezi falsifiye edilebilir kılar.
- Alternatifler: Probe timeout/threshold değişikliği responsiveness yerine kubelet
  toleransını; request+limit birlikte değişikliği scheduling ve quota'yı karıştırdığı
  için reddedildi. `300m` gözlenen burst'ü kapsamaz; `1000m` gereksiz geniş ilk adımdır.
- Fayda: Resource-quota hipotezi tek değişkenle sınanır; probe semantiği ve scientific
  network-delay eşikleri korunur.
- Bedel ve sınırlılık: 500m daha yüksek host burst'üne izin verir, başarı garantisi
  değildir ve `002` gözlemsel referansına dayanır. Geçse bile scientific replacement
  veya fault yetkisi vermez; canonical merge sonrası ayrı runtime onayı gerekir.
- İlk uygulama sonucu: `ob-network-resource-compat-001`, overlay sonrası canlı JSON
  ayrıştırmasında JSON dışı birleşik kubectl satırı nedeniyle stability/measurement
  öncesi invalid/incomplete kapandı. Rollback doğrulaması aynı parser kusuruyla eksik;
  Minikube stopped, host `0/0/0`, 4/4 seal geçti. ID kullanılmaz; 500m ve eşikler
  değişmez, parser fix/replacement ayrı commit gerektirir.

## D-051 - Kubectl JSON kanal ayrımı ve değişmeyen resource compatibility replacement

- Durum: **Kabul edildi teknik fail-closed düzeltmesi; `001` invalid kalır**
- Karar: JSON get çağrıları `minikube kubectl` stdout/stderr birleşiminden çıkarılıp
  deploy tarafından yapılandırılmış doğrudan `kubectl` stdout kanalından okunur;
  stderr JSON parser'a verilmez. D-050 koşulları değişmeden yeni benzersiz
  `ob-network-resource-compat-002` ön-kaydedilir.
- Gerekçe: `001`de JSON dışı wrapper satırı hem canlı deployment hem rollback JSON
  parse'ını bozdu. Payload ve diagnostic kanalını ayırmak veri formatı sınırını düzeltir.
- Alternatifler: JSON öncesindeki ilk `{` karakterini aramak gerçek bozuk çıktıyı
  gizleyebileceği; stderr'i sessizce yutmak tanıyı kaybettireceği; `001`i tekrar
  kullanmak immutable kimliği ihlal edeceği için reddedildi.
- Fayda: JSON parser yalnız makine-okunur stdout alır; native nonzero exit yine
  fail-closed kalır ve stderr terminal kanıtında görünür.
- Bedel ve sınırlılık: Doğrudan kubectl context'inin deploy tarafından doğru kurulmuş
  olmasına bağlıdır. Replacement canonical merge ve ayrı runtime onayı olmadan
  çalıştırılmaz; D-050 eşikleri/probe/resource/fault yetkisi değişmez.
- Uygulama sonucu: `ob-network-resource-compat-002` base, active run-ID ve workload
  kapılarını geçti; overlay rollout sonrası doğrudan kubectl çıktısındaki JSON dışı
  `k...` satır yine parse'ı durdurdu. Stability/resource ölçümü başlamadı, rollback
  JSON'u oluşmadı; Minikube stopped, host `0/0/0` ve 4/4 seal geçti. Run invalid ve
  ID kullanılamaz. Bu sonuç D-050 koşul/eşiklerini değiştirmez; yeni replacement bu
  sonuç kaydında belirlenmez.

## D-052 - Native JSON süreç kanalı izolasyonu ve değişmeyen ikinci replacement

- Durum: **Kabul edilen teknik fail-closed düzeltmesi; `001` ve `002` invalid kalır**
- Karar: Native JSON komutları stdout ve stderr'i OS dosya yönlendirmesiyle ayıran
  ortak helper üzerinden çalışır. Yalnız stdout JSON parser'a girer; stderr ayrı
  diagnostic logda korunur, boş stdout ve nonzero exit fail-closed olur. D-050
  koşulları değişmeden benzersiz `ob-network-resource-compat-003` ön-kaydedilir.
- Gerekçe: D-051 kaynak-metin testi `2>&1` birleşimini engelledi fakat canlı native
  süreç kanal izolasyonunu sınamadı; `002`de doğrudan kubectl çağrısı yine JSON dışı
  `k...` ile parse'ı durdurdu. Gerçek child-process fixture bu sınırı doğrular.
- Alternatifler: İlk `{` sonrasını parse etmek bozuk çıktıyı gizlediği; stderr'i
  atmak tanı kanıtını kaybettiği; eşikleri/probe'u değiştirmek parser kusuruyla ilgisiz
  bilimsel değişken eklediği için reddedildi.
- Fayda: Makine-okunur payload ile diagnostic kanal fiziksel olarak ayrılır ve hata
  ayrıntısı korunur; nonzero exit sessiz başarıya dönüşmez.
- Bedel ve sınırlılık: Geçici dosya I/O'su ekler ve canlı kubectl/context doğruluğunu
  garanti etmez. `003`, canonical merge ve ayrı runtime onayı olmadan çalıştırılmaz;
  geçiş scientific fault yetkisi değildir.
- Uygulama sonucu: `003` base/run-ID/workload kapılarını geçti; ilk canlı JSON
  çağrısında `KJson` içindeki `[string[]]$Args` otomatik değişken çakışması nedeniyle
  helper boş argümanı reddetti. Stability/ölçüm başlamadı, rollback JSON'u oluşmadı;
  Minikube stopped, host `0/0/0`, seal/replay `4/4` geçti. Run invalid ve ID
  kullanılamaz; D-050 koşul/eşikleri değişmez, replacement bu sonuçta belirlenmez.

## D-053 - PowerShell otomatik Args çakışmasını kaldıran değişmeyen replacement

- Durum: **Kabul edilen teknik binding düzeltmesi; `001/002/003` invalid kalır**
- Karar: `KJson` dizi parametresi `$Args` yerine `$KubectlArguments` adını kullanır;
  runner testi otomatik değişken adını açıkça yasaklar ve doğru helper aktarımını
  zorunlu kılar. D-050 koşulları değişmeden `ob-network-resource-compat-004`
  benzersiz ID ile ön-kaydedilir.
- Gerekçe: `003`te positional argümanlar otomatik `$Args` çakışması nedeniyle boş
  bağlandı; native helper boş çağrıyı doğru biçimde reddetti. Kusur bilimsel tasarımda
  değil çağıran PowerShell binding katmanındadır.
- Alternatifler: Helper'ın boş argümanı kabul etmesi fail-closed sözleşmesini bozacağı;
  çağrıları string birleştirmeye çevirmek quoting/injection riski ekleyeceği; aynı ID'yi
  yeniden kullanmak immutability'yi ihlal edeceği için reddedildi.
- Fayda: Kubectl argüman dizisi açık ve test edilebilir biçimde helper'a aktarılır;
  stdout/stderr izolasyonu korunur.
- Bedel ve sınırlılık: Statik binding testi canlı cluster davranışının yerine geçmez.
  `004` canonical merge ve ayrı runtime onayı olmadan çalıştırılamaz; geçiş scientific
  fault veya sonraki akademik aşama yetkisi değildir.
- Uygulama sonucu: `004` lifecycle, 13/13 metric/180 sn, throttling `18/1127`, CPU
  pressure `+0,534809 sn`, memory/node/host/rollback ve 19/19 seal kapılarını geçti.
  Buna karşın verifier sonucu hard-coded `002` run-ID taşıdı ve provenance eşleşmesini
  gate etmedi. Fiziksel compatibility kanıtı korunur fakat run fail-closed invalid;
  ID kullanılamaz ve D-050 eşikleri sonuçtan sonra değişmez.

## D-054 - Resource compatibility run-manifest provenance kapısı

- Durum: **Kabul edilen fail-closed provenance düzeltmesi; `004` invalid kalır**
- Karar: Runner immutable `run-manifest.json` üretir. Verifier zorunlu
  `ExpectedRunId`, artifact klasör adı ve manifest `run_id` üçlüsünü eşleştirir;
  telemetry ID, workload, 500m/100m ve no-fault sözleşmesini de doğrular. D-050
  koşulları değişmeden `ob-network-resource-compat-005` ön-kaydedilir.
- Gerekçe: `004` bütün fiziksel/lifecycle kapılarını geçmesine rağmen verifier
  hard-coded `002` raporladı ve provenance eşleşmesini gate etmedi. Validity için
  ölçüm doğruluğu ile kimlik doğruluğu bağımsız zorunludur.
- Alternatifler: Klasör adını tek başına güvenilir saymak manifest içeriğini; verifier
  çıktısını sonradan elle düzeltmek immutable receipt'i; `004`ü geriye dönük valid
  yapmak ön-kayıt ve fail-closed ilkesini ihlal edeceği için reddedildi.
- Fayda: Yanlış ID ile doğru görünen receipt üretilemez; positive ve iki negative
  fixture provenance sırasını davranışsal olarak sınar.
- Bedel ve sınırlılık: Yeni manifest artifact'i ve zorunlu verifier parametresi ekler.
  `005` canonical merge ve ayrı runtime onayı olmadan çalıştırılmaz; geçiş scientific
  fault veya sonraki akademik aşama yetkisi değildir.
- Uygulama sonucu: `005` expected/klasör/manifest provenance, lifecycle, 13/13
  metric/180 sn, throttling `16/1154`, CPU pressure `+0,498235 sn`, memory/node/host,
  rollback ve 19/19 seal/replay kapılarını geçti. Valid no-toxic compatibility sonucu
  D-050/O-020'yi kapatır; fault/modeling verisi veya otomatik sonraki-aşama yetkisi
  değildir.

## D-055 - 500m kaynak kapısı sonrası scientific network-delay replacement

- Durum: **Kabul edilen tasarım/ön-kayıt; canlı fault henüz yürütülmedi**
- Karar: Benzersiz `ob-netdelay-15u-006`, valid D-050/D-054 compatibility kanıtıyla
  `network-delay-resource-compatibility` overlay'ini kullanır. Server `500m/100m`;
  workload 15/1/1, target, ramp, lifecycle, effect, SLO ve receipt eşikleri değişmez.
  RecordId host, native JSON, run-manifest ve canlı resource kapıları fault öncesidir.
- Gerekçe: `005` no-toxic compatibility kapılarını geçti; eski scientific runner 200m
  overlay ve toplam host sayımı kullandığı için kanıtı güvenle taşımıyordu.
- Alternatifler: Eski 200m koşulu bilinen karıştırıcıyı, probe değişikliği yeni değişkeni,
  eski ID kullanımı immutability ihlalini doğuracağı için reddedildi.
- Fayda: Scientific fault ile resource/probe kararsızlığı ayrıştırılır; frozen hipotez
  karşılaştırılabilir kalır.
- Bedel ve sınırlılık: 500m yeni deployment revision'dır. Canonical merge ve ayrı canlı
  onay gerekir; bu commit fault, model, LLM veya GAT çalıştırmaz.
- Uygulama sonucu: `006`, compositional overlay verifier'ın base patch yolunu
  çözememesiyle fault/warmup öncesi invalid kapandı; rollback, host 0/0/0 ve 6/6 seal
  geçti. ID kullanılmaz; D-055 koşulları ve eşikleri değişmez.

## D-056 - Compositional overlay doğrulama kaynağının ayrılması

- Durum: **Kabul edilen tooling düzeltmesi/ön-kayıt; canlı fault henüz yürütülmedi**
- Karar: Benzersiz `ob-netdelay-15u-007` için statik proxy doğrulayıcı kaynak patch'in
  bulunduğu `network-delay-design` kökünü okur; deploy ve canlı resource kapısı ise
  değişmeden `network-delay-resource-compatibility` overlay'ini ve `500m/100m` sınırını
  kullanır. D-055 workload, target, ramp, lifecycle, effect, SLO ve receipt eşikleri
  değişmez.
- Gerekçe: Kustomize üst overlay'i base kaynaklarını birleştirir; dosya-tabanlı statik
  doğrulayıcı bu birleşimi kendiliğinden çözmediği için `006` fault öncesi kapandı.
- Alternatifler: Patch'i üst overlay'de kopyalamak iki kaynak doğruluk noktası yaratır;
  verifier'ı kaldırmak güvenlik kapısını zayıflatır; `006`yı tekrar kullanmak immutable
  kimlik kuralını ihlal eder. Bu seçenekler reddedildi.
- Fayda: Kaynak güvenlik sözleşmesi ile deploy edilen kaynak bütçesi ayrı ve bağımsız
  doğrulanırken bilimsel koşullar karşılaştırılabilir kalır.
- Bedel ve sınırlılık: Runner iki açık overlay yolu taşır. `007` canonical merge ve ayrı
  canlı onay olmadan yürütülmez; bu karar model, LLM veya GAT yetkisi değildir.
- Uygulama sonucu: `007`, runner'ın non-interactive `ShouldProcess` girişinde bilimsel
  preflight, cluster ve lifecycle başlamadan null-reference ile invalid kapandı.
  Minikube stopped, host `0/0/0` ve 5/5 diagnostic seal/replay geçti. ID kullanılamaz;
  bilimsel koşullar/eşikler değerlendirilmedi ve değişmez. Replacement ayrı commit ister.

## D-057 - Non-interactive runner onay giriş noktası

- Durum: **Kabul edilen tooling düzeltmesi/ön-kayıt; canlı fault henüz yürütülmedi**
- Karar: Benzersiz `ob-netdelay-15u-008`, zorunlu `ExecutionApproved` kapısını korur;
  `ShouldProcess` için `ConfirmImpact=Low` kullanarak non-interactive otomatik prompt'u
  kaldırır ve `-WhatIf` no-mutation davranışını fixture ile doğrular. D-055/D-056'nın
  bütün bilimsel koşulları ve eşikleri değişmez.
- Gerekçe: `007`, bilimsel preflight başlamadan high-impact confirmation host'u
  bulunmadığı için null-reference üretti. Açık execution switch'i zaten kasıt kapısıdır.
- Alternatifler: `ShouldProcess`i kaldırmak dry-run kabiliyetini; her çağırana
  `-Confirm:$false` yüklemek merkezi güvenceyi kaybettirir. Aynı ID'yi kullanmak
  immutability kuralını ihlal eder. Bu seçenekler reddedildi.
- Fayda: Interactive ve non-interactive çağrı yolları aynı, test edilebilir giriş
  sözleşmesini kullanır; tooling değişikliği bilimsel değişkenlerden ayrılır.
- Bedel ve sınırlılık: `ConfirmImpact` tek başına yetkilendirme değildir; mandatory
  `ExecutionApproved`, canonical merge, ayrı canlı onay ve bütün fresh kapılar sürer.
- Uygulama sonucu: `008`, tam lifecycle, D-038 25/restart 0, coverage 60/60, median
  `3,238 -> 755,233 ms`, fiziksel etki `+751,995 ms`, latency manifestation,
  host `0/0/0` ve raw/enriched/schema-v3/final replay kapılarıyla geçerli tamamlandı.
  İlk geçerli network-delay dataset adayıdır; tek run tekrarlanabilirlik/model başarısı
  veya otomatik sonraki aşama yetkisi değildir. pwsh 7 raw UTC-ms cast farkı arşivi
  değiştirmeyen ayrı bir portability sınırlılığı olarak korunur.

## D-058 - Network-delay portability ve randomize eşlenmiş tekrarlanabilirlik pilotu

- Durum: **İleriye dönük durduruldu; D-061–D-066 mentor kapılarıyla superseded**
- Karar: Önce raw-log UTC verifier'ı Windows PowerShell 5.1 ve pwsh 7 altında ham
  canonical JSON string + invariant `DateTimeOffset` ile eşdeğer çalışmalıdır. Sonra
  `ob-netdelay-15u-008` randomize edilmemiş pilot olarak korunarak dört yeni eşlenmiş
  blok yürütülür. Seed `20260821` ile dondurulan sıra iki `fault-control`, ardından iki
  `control-fault` bloktur; canonical run kimlikleri
  `P2-NETWORK-DELAY-REPEATABILITY-001/randomization-plan.json` içindedir.
- Gerekçe: Tek geçerli fault run'ı fiziksel uygulanabilirliği gösterir fakat run-arası
  varyansı veya sıra/gün/host etkisini ayıramaz. Aynı run içindeki 60 pencere bağımsız
  deney birimi değildir. Eşlenmiş no-toxic kontroller sistem driftini görünür kılar;
  dengeli sıra cold-start ve carryover etkilerini tek yönde yüklemeyi azaltır.
- Alternatifler: Yalnız iki ek fault ile üç-run betimsel özet, kontrolsüz olduğu için
  confirmatory örnek büyüklüğü hesabına temel seçilmedi. Baştan 24/30/60 run dondurmak,
  network-delay run-arası varyansı bilinmediği için gereksiz veya yetersiz örnek riski
  taşır. `008`i geriye dönük randomize sete katmak reddedildi.
- Fayda: Dört çift ilk run-arası varyans, false-manifestation ve sıra etkisi tahminini
  sağlar; sonraki güven aralığı/equivalence/power hedefi gerçek pilot kanıtıyla seçilir.
- Bedel ve sınırlılık: Sekiz yeni uzun lifecycle maliyetlidir; dört çift nihai model
  yeterliliği veya dar oran güven aralığı sağlamaz. Invalid run korunur ve otomatik
  ikame edilmez. Her canlı slot canonical merge, ayrı runtime onayı ve fresh kapılara
  bağlıdır. Dataset v1/model/LLM/GAT geçişi ayrıca akademik karar ister.
- İlk geçerli slotun kapanış raporu araştırmanın mevcut aşamasını şemayla gösterecek;
  yapılan işlem, ölçüm/test ve bunların temel savunma tezindeki değeri açıkça bağlanacaktır.
- D-061–D-066 sonrası dört eşlenmiş `750 ms` bloğun kalan slotları yürütülmez. Tamamlanmış
  `008` ve `repeat-001` geçerli tarihsel pilot kanıtı olarak korunur; yeni ladder veya
  confirmatory örnek sayısına taşınmaz.

## D-059 - İlk randomize network-delay fault slotunun ön-kaydı

- Durum: **Kabul edilen D-058 uygulaması; tooling/ön-kayıt, canlı fault yetkisiz**
- Karar: D-058 immutable çizelgesinin ilk `fault-control` bloğu
  `ob-netdelay-15u-repeat-001` ile başlar. Aktif deployment/observability run-ID,
  fault profili, toxic manager ve scientific runner bu benzersiz kimliğe bağlanır.
  D-041/D-055/D-058 workload, hedef, 500m/100m kaynak, `0->750 ms` ramp,
  `300/300/120/300/300`, `>=500 ms` etki, SLO ve kapanış kapıları değişmez.
- Gerekçe: #81 portability/randomizasyon kararını canonical hale getirdi. İlk slotun
  provenance'ı çalıştırmadan önce tek revisionda dondurulmadan canlı ölçüm yapmak,
  run-ID ile gerçek deployment/telemetry bağını zayıflatır.
- Alternatifler: `008`i tekrar kullanmak immutability'yi; sırayı kontrol ile değiştirmek
  ön-kayıtlı randomizasyonu ihlal eder. Fault sonucunu gördükten sonra profil/eşik
  seçmek post-hoc bias oluşturur; bu seçenekler reddedildi.
- Fayda: İlk bağımsız randomize fault tekrarı pilot `008` ile aynı frozen koşullarda
  karşılaştırılabilir; sonraki `control-001` slotunun yeri sonuçtan etkilenmez.
- Bedel ve sınırlılık: Tek yeni fault run tekrarlanabilirliği kanıtlamaz. Merge canlı
  onay değildir; fresh kapılar ve ayrı runtime onayı gerekir. Invalid sonuç korunur,
  ID kullanılmaz ve replacement/sıra kararı otomatik verilmez.
- Uygulama sonucu: `ob-netdelay-15u-repeat-001`, D-038 25/restart 0, coverage 60/60,
  median `5,548 -> 755,171 ms`, fiziksel etki `+749,623 ms`, ilk semptom
  `29,397 sn`, latency manifestation `104,397 sn`, host `0/0/0` ve bütün
  raw/enriched/schema-v3/final replay kapılarıyla geçerli tamamlandı. `008/repeat-001`
  etki ortalaması `750,809 ms`, sample SD `1,677 ms`, CV yaklaşık `%0,223`tür. Bu ilk
  bağımsız fault tekrarında betimsel tutarlılıktır; blok `1/2` slottadır ve sıradaki
  `control-001` tamamlanmadan eşlenmiş blok veya genel tekrarlanabilirlik kapanmaz.

## D-060 - İlk eşlenmiş no-toxic kontrolün metadata ve geçerlilik sözleşmesi

- Durum: **Uygulanmadan durduruldu; D-061–D-066 ile superseded**
- Karar: `ob-netdelay-15u-control-001`, birinci `fault-control` bloğunun ikinci slotudur.
  Aynı proxy overlay, workload `15/1/seed 1`, 500m/100m kaynak ve toplam
  `300/300/120/300/300` lifecycle kullanılır; toxic oluşturulamaz. 120/300 saniyelik
  fazlar `matched_ramp_interval/matched_steady_interval` olarak adlandırılır, injection
  değildir. Pre/mid/post/cleanup API snapshotlarında `toxics=[]`, baseline/matched
  steady coverage `>=48/48`, frozen SLO'da `failure_manifestation=null`, pod/host/
  telemetry/rollback/receipt kapıları zorunludur. Latency farkı eşiksiz betimseldir.
- Gerekçe: Fault runner semantiğini kontrole taşımak sahte injection metadata'sı ve
  `physical_effect_verified=true` beklentisi üretir. `repeat-001` sonucundan kontrol
  latency eşiği türetmek post-hoc bias olur. Kontrolün görevi sistemin fault yokken
  yanlış manifestation üretip üretmediğini ve paired drift'i ölçmektir.
- Alternatifler: Mevcut fault runner'ı yalnız ramp çağrısını atlayarak kullanmak;
  normal-baseline runner'ı proxy/lifecycle eşleşmesi olmadan yeniden etiketlemek; veya
  `008/repeat-001` dağılımından kontrol eşiği seçmek reddedildi.
- Fayda: Treatment'ın tek farkı toxic varlığı olur; zaman, overlay, workload ve kaynak
  maruziyeti eşlenirken kontrol geçerliliği bilimsel fault etkisiyle karıştırılmaz.
- Bedel ve sınırlılık: Yeni runner, analyzer ve metadata verifier gerekir. Bu karar
  bunları uygulamaz ve canlı onay değildir. Invalid kontrol korunur; tek paired blok
  genel tekrarlanabilirlik veya Dataset v1 yeterliliği sağlamaz.

## D-061 - Fault öncesi nicel headroom ve etki fizibilitesi kapısı

- Durum: **Kabul edildi; tüm yeni fault ön-kayıtları için bağlayıcı**
- Karar: Her yeni fault profili, canlı enjeksiyondan önce aktif servis limit/request
  değerleri, en az üç geçerli normal run dağılımı, önerilen fault büyüklüğü, beklenen
  fiziksel etki, SLO'ya kalan headroom ve belirsizlik payını içeren makine-okunur bir
  fizibilite hesabı taşımalıdır. Hesap, önerilen büyüklüğün SLO bölgesine ulaşmasını
  makul göstermiyorsa veya aktif deployment ile doğrulanamıyorsa fault yetkisizdir.
- Gerekçe: 200m limitli servise 50–150m ek CPU talebi fiziksel olarak tekrarlanmış,
  ancak 35 attempt sonunda geçerli manifestation `0/15` kalmıştır. Basit headroom
  hesabı uzun lifecycle maliyetinden önce düşük etki olasılığını görünür kılabilirdi.
- Alternatifler: Yalnız injector komutuna veya tek normal ortalamaya güvenmek; etkiyi
  canlı koşularla deneme-yanılma yoluyla aramak; sonucu gördükten sonra şiddeti
  artırmak reddedildi.
- Fayda: Uygun olmayan fault büyüklükleri pahalı koşulardan önce elenir; seçimin
  gerekçesi bağımsız olarak yanlışlanabilir olur.
- Bedel ve sınırlılık: Headroom hesabı kuyruklanma ve doğrusal olmayan sistem etkilerini
  kesin tahmin etmez. Bu nedenle enjeksiyonun yerine geçmez; yalnız canlı çalıştırma
  öncesi zorunlu bir uygunluk kapısıdır.

## D-062 - İki-workload network-delay merdiveni

- Durum: **Kabul edildi; yeni P2 tasarımının bağlayıcı fault ekseni**
- Karar: Erken-tahmin adayı network delay, `25/50/100/250/500 ms` seviyelerinde ve
  iki onaylı workload düzeyinde sürümlü hücreler olarak incelenir. Her hücre aynı
  hedef edge, jitter `0`, lifecycle, SLO, telemetri ve cleanup sözleşmesini korur.
  `750 ms` altındaki `008` ve `repeat-001` yalnız tarihsel exploratory pilotlardır.
- Gerekçe: Tek `750 ms` noktası doğrudan manifestation üretmiş ve lead-time geçiş
  bölgesini örneklememiştir. Merdiven, ilk semptom ile manifestation arasındaki
  ölçülebilir bölgeyi ve workload etkileşimini prospektif olarak arar.
- Alternatifler: 750 ms düzeyinde daha fazla tekrar, yalnız tek workload veya sürekli/adaptif
  sonuç-bağımlı şiddet araması; geçiş bölgesi ve post-hoc seçim riski nedeniyle
  reddedildi.
- Fayda: Şiddet-cevap eğrisi, eşik bölgesi ve pozitif lead-time için açık kanıt sağlar.
- Bedel ve sınırlılık: Hücre sayısı ve koşu maliyeti artar. Ladder taraması nihai
  model örneklemi değildir ve sonuç görülerek ara seviyeler eklenemez.

## D-063 - 500m sistem profili için baseline reset ve probe-path ayrımı

- Durum: **Kabul edildi; yeni ladder koşularından önce zorunlu**
- Karar: Recommendationservice server CPU limitinin `200m -> 500m` değişmesi maddi
  sistem değişikliğidir. Eski altı normal baseline yeni 500m treatment/control
  karşılaştırmasında kullanılamaz; aynı 500m/100m resource profili, iki workload ve
  yeni benzersiz run ID'leriyle normal baseline'lar sıfırdan toplanır. Scientific
  network delay yalnız kullanıcı isteği hedef edge'ine uygulanır; readiness/liveness/
  health path'i toxic/proxy gecikmesinin dışında olduğu runtime kanıtıyla doğrulanır.
- Gerekçe: Kaynak limiti normal latency, throttling ve pod davranışını değiştirir.
  Ayrıca önceki restart zinciri network fault'undan önce liveness probe davranışıyla
  karışmıştır.
- Alternatifler: Eski 200m normalleri yeniden kullanmak, istatistiksel düzeltmeyle
  profil farkını gidermek veya probe timeout'unu genişletmek reddedildi. Bunlar sistem
  sürümünü ve fault etkisini birbirine karıştırır.
- Fayda: Normal ve fault koşulları aynı sistem sürümünde karşılaştırılır; probe restartı
  scientific manifestation gibi yorumlanmaz.
- Bedel ve sınırlılık: Altı normal baseline yeniden toplanır ve önceki 200m verisi
  yalnız tarihsel/karşılaştırma dışı kanıt olarak kalır.

## D-064 - Prospektif örneklem büyüklüğü kapısı

- Durum: **Kabul edildi çalışma hedefi; confirmatory collection henüz yetkisiz**
- Karar: Bağımsız birim incident/run'dır; aynı run içindeki 5 saniyelik pencereler
  örnek sayısını artırmaz. Önerilen model ile rule baseline'ın aynı pozitif incident'lar
  üzerindeki eşlenmiş event-level doğruluk karşılaştırmasında iki taraflı
  `alpha=0,05`, güç `0,80`, en küçük anlamlı iyileşme `25` yüzde puanı ve toplam
  discordant-pair oranı `0,45` varsayımıyla McNemar yaklaşımı yaklaşık `57` pozitif
  incident gerektirir; attrition ve invalid run payı için hedef `60` bağımsız pozitif
  incident olarak dondurulur. False-alarm/hour ve negatif sınıf davranışı için ayrıca
  `60` bağımsız normal kontrol run hedeflenir; bu kontroller McNemar güç hesabına girmez.
- Yeniden üretilebilir hesap: `n=((1,959964+0,841621)^2*0,45)/(0,25^2)=56,514`;
  yukarı yuvarlama `57`, operasyonel hedef `60`.
- Gerekçe: En az bir pozitif olay model/baseline karşılaştırması veya belirsizlik
  tahmini için yeterli değildir. Olay-bazlı güç hesabı, pencere düzeyinde sahte örnek
  büyüklüğünü engeller.
- Alternatifler: Eski genel 40–50 run hedefi, pencere sayısını örnek saymak veya pilot
  sonucu görülünce hedef belirlemek reddedildi.
- Fayda: Confirmatory maliyet ve başarı ölçütü baştan görünür olur.
- Bedel ve sınırlılık: Yüzde 25 puan ve 0,45 discordance çalışma varsayımlarıdır.
  Ladder pilotu yalnız nuisance/attrition yeniden tahmini için kullanılabilir; hedefi
  sonuç yönüne göre küçültmek yeni açık karar olmadan yasaktır.

## D-065 - Network-delay takvim ve fault-sınıfı değiştirme kapısı

- Durum: **Kabul edildi bağlayıcı durdurma kuralı**
- Karar: Son tarih `2026-09-15`tir. Bu tarihe kadar ladder taramasında en az bir
  workload-delay hücresinde üç geçerli bağımsız tekrarın en az ikisinde frozen SLO
  manifestation ve en az `15 saniye` pozitif lead-time görülmezse network delay
  erken-tahmin fault adayı olarak durdurulur. Yeni fault sınıfı ayrı araştırma kararı,
  headroom hesabı, normal baseline ve ön-kayıt olmadan başlatılamaz.
- Gerekçe: Açık süre sınırı olmayan negatif pilotlar, veri üretmeyen fault üzerinde
  sınırsız tooling ve koşu maliyeti oluşturabilir.
- Alternatifler: Belirsiz biçimde daha fazla koşu, yalnız fiziksel etkiye dayanarak
  devam veya tarihi sonuçtan sonra seçmek reddedildi.
- Fayda: Kaynak kullanımı ve karar sorumluluğu önceden belirlenir.
- Bedel ve sınırlılık: Takvim operasyonel kesintilere duyarlıdır; tarih değişikliği
  ancak süre dolmadan, sonuçlara bakılmadan ve gerekçeli yeni kararla yapılabilir.

## D-066 - Mentor kapılarının mevcut P2 akışına uygulanması

- Durum: **Kabul edildi; ileriye dönük geçiş kararı**
- Karar: D-058'in kalan 750ms paired slotları ve uygulanmamış D-060 `control-001`
  yürütülmez. `ob-netdelay-15u-008` ve `ob-netdelay-15u-repeat-001` geçerli ama
  exploratory tarihsel kanıttır; ladder, 500m yeni normal baseline veya 60-incident
  confirmatory hedefinin parçası sayılmaz. Sonraki canlı iş yalnız D-061–D-065
  kanıtları ve ayrı sürümlü ladder ön-kaydı tamamlandıktan sonra başlayabilir.
- Gerekçe: Mentor dönütü mevcut tek-nokta tekrar planından daha güçlü prospektif
  tasarım, karşılaştırılabilir baseline, örneklem ve takvim sınırı istemektedir.
- Alternatifler: D-058'i bitirip sonra ladder'a geçmek veya tamamlanmış 750ms koşuları
  yeni plana geriye dönük katmak reddedildi.
- Fayda: Geçmiş kanıt bozulmadan yeni metodolojik standart hemen uygulanır.
- Bedel ve sınırlılık: Hazırlanmış kontrol tooling'i kullanılmayabilir; bu maliyet
  scientific karşılaştırılabilirlik lehine kabul edilir.

## D-067 - 500m network-delay normal topology, belirsizlik ve toplama sırası

- Durum: **Kabul edildi; tooling/merge gerektirir, canlı normal toplama bu aşama için genel onaylı**
- Karar: D-063 yeni normalleri ladder treatment ile aynı no-toxic Toxiproxy overlay
  altında, recommendationservice `500m/100m`, workload `10u/15u`, seed `1` ve
  `300/300` warmup/baseline ile toplar. Her workload için üç bağımsız geçerli run
  gerekir. Seed `20260821` ile sonuç görülmeden dondurulan sıra
  `15u-001,15u-002,10u-001,10u-002,15u-003,10u-003`tür. Her run'ın üst-kuyruk özeti,
  300 saniyelik baseline içindeki nonempty 5 saniye product-detail window-p95 değerlerinin
  maksimumudur. Belirsizlik payı `max(5ms, üç run-level üst-kuyruk özetinin max-min
  aralığı)`; normal üst sınır üç run-level özetin maksimumudur. Headroom ve aday margin formülleri D-061
  profilindeki gibidir; sonuç karar-desteğidir, severity seçimi veya fault yetkisi değildir.
- Gerekçe: Overlay eşleme configuration confounding'i azaltır. Üç run ile bootstrap
  veya parametrik tail çıkarımı zayıftır; run-level maksimum ve gözlenen aralık şeffaf,
  muhafazakâr ve yeniden üretilebilirdir. 5ms tabanı D-042'nin prospektif kabul edilebilir
  proxy-overhead sınırıdır ve sonuçlara göre değiştirilemez. Dengeli randomizasyon gün/sıra
  etkisini workload ile tamamen eşleştirmemeyi amaçlar.
- Alternatifler: Base topology; bootstrap üst güven sınırı; parametrik prediction bound;
  workload'ları blok halinde toplamak veya eski 200m/750ms pencerelerini kullanmak
  reddedildi. İlk üçü küçük-n varsayımı/konfigürasyon farkı, son ikisi sıra etkisi ve
  D-063 leakage riski taşır.
- Fayda: Ladder hücrelerinden önce aynı sistem sürümünde iki workload'un normal kuyruğu
  ve belirsizliği ölçülür; hesap koddan bağımsız olarak savunulabilir.
- Bedel ve sınırlılık: Altı uzun no-fault run gerekir. Maksimum+range yaklaşımı gerçek
  population tail garantisi değildir ve aday gecikmenin frontend latency'ye bire bir
  taşındığını kanıtlamaz.

## D-068 - İlk 500m normalin geçersiz kapanışı ve yeni kimlikli telafisi

- Durum: **Kabul edildi; operasyonel düzeltme ve aynı koşullu telafi run'ı bu aşama için genel onaylı**
- Karar: `ob-netdelay-500m-normal-15u-001`, bilimsel pencere tamamlansa bile
  PowerShell'in case-insensitive, salt-okunur `$Host` yerleşik değişkeniyle kapanış
  değişkeni çakıştığı ve scientific metadata/final receipt üretilmediği için geçersizdir.
  Tanısal `299,901ms` D-067 hesabına alınmaz ve run ID tekrar kullanılmaz. Dondurulmuş
  ilk sıra slotu, yalnız değişken adı düzeltildikten ve regresyon kapısı geçtikten sonra
  aynı workload/topoloji/zamanlama/eşiklerle `ob-netdelay-500m-normal-15u-004` olarak
  hemen telafi edilir; kalan randomize sıra değişmez.
- Gerekçe: Eksik kapanış kapısını sonradan bilimsel geçerli saymak fail-closed sözleşmesini
  bozar. Aynı slotu yeni kimlikle telafi etmek, invalid kanıtı korurken workload sıra
  dengesini mümkün olduğunca sürdürür.
- Alternatifler: `15u-001`i tanısal veriye dayanarak geçerli saymak; aynı ID'yi yeniden
  kullanmak; slotu atlayıp sıraya devam etmek; eşik/topolojiyi değiştirmek reddedildi.
- Fayda: Kanıt soyu ve falsifiye edilebilir kapanış korunur; teknik hata akademik
  sonuç veya eşik değişikliği gibi yorumlanmaz.
- Bedel ve sınırlılık: Ek bir uzun no-fault run gerekir ve takvim etkisi tamamen yok
  edilemez; bu koşu yalnız üç geçerli 15u tekrardan biri olabilir.

## D-069 - İkinci kapanış hatası ve çapraz kimlik sözleşmesi kapısı

- Durum: **Kabul edildi; aynı koşullu yeni kimlikli telafi bu aşama için genel onaylı**
- Karar: `ob-netdelay-500m-normal-15u-004`, metadata verifier'ın runner'dan ayrı
  eski allowlist'i nedeniyle final receipt öncesi reddedildiğinden geçersizdir;
  tanısal `605,978ms` hesaba alınmaz ve ID tekrar kullanılmaz. İlk slot aynı koşullarda
  `ob-netdelay-500m-normal-15u-005` ile telafi edilir. Canlıdan önce runner ve metadata
  verifier'ın tüm kalan etkili run ID'lerini birlikte kabul ettiğini statik regresyon
  testi kanıtlar; verifier başarısız kontrol adlarını çıktılar.
- Gerekçe: İki yürütme bileşenindeki çoğaltılmış kimlik sözleşmesi sessiz drift üretti.
  Çapraz kontrol yalnız bu operasyonel uyumsuzluğu kapatır; bilimsel tasarımı değiştirmez.
- Alternatifler: `15u-004`ü sonradan receipt üreterek geçerli saymak; verifier'ı kaldırmak;
  aynı ID'yi kullanmak veya sonucu eşiğe göre seçmek reddedildi.
- Fayda: Yeni run başlamadan yürütme ve bağımsız doğrulama aynı kimlik kümesi üzerinde
  fail-closed eşlenir; hata çıktısı hangi kontrolün reddettiğini açıklar.
- Bedel ve sınırlılık: Üçüncü bir 15u denemesi gerekir. Statik eşleme testi diğer runtime
  arızalarını garanti etmez; bütün kapanış kapıları yine canlıda geçmelidir.

## D-070 - Normal metadata/finalizer seed sözleşmesi ve üçüncü telafi

- Durum: **Kabul edildi; aynı koşullu `15u-006` telafisi bu aşama için genel onaylı**
- Karar: `15u-005`, metadata 15/15 geçse de shared finalizer top-level `random_seed`
  beklediği için valid receipt olmadan invaliddir; `1082,282ms` kullanılmaz. Normal
  metadata, hashlenen workload profilindeki seed'i ayrıca top-level `random_seed=1`
  olarak taşır ve verifier bunu kontrol eder. İlk slot aynı koşullarla yeni `15u-006`
  ID'siyle telafi edilir.
- Gerekçe: Receipt/verifier sözleşmesi seed'i karşılaştırır; üretici aynı alanı açıkça
  sağlamalıdır. Bu provenance düzeltmesidir, workload veya akademik eşik değişikliği değildir.
- Alternatifler: Finalizer/verifier seed kontrolünü kaldırmak, eksik alanı null saymak,
  `15u-005`i sonradan geçerli kılmak veya ID'yi yeniden kullanmak reddedildi.
- Fayda: Metadata, workload ve receipt seed soyu aynı kapanış zincirinde doğrulanır.
- Bedel ve sınırlılık: Ek bir uzun koşu gerekir; entegrasyon testi canlı sistemin tüm
  olası arızalarını garanti etmez.
- Uygulama sonucu: `ob-netdelay-500m-normal-15u-006` tüm kapanış kapılarıyla geçerli
  tamamlandı; run-level üst-kuyruk `539,155ms`, coverage 60/60 ve manifestation null.
  Bu yalnız ilk 15u tekrar (`1/3`) olup headroom/severity kararı üretmez.
- İzleyen sonuç: `ob-netdelay-500m-normal-15u-002` de geçerli tamamlandı; run-level
  üst-kuyruk `374,397ms`, coverage 60/60 ve manifestation null. 15u uygunluğu `2/3`;
  iki-run spread `164,758ms` yalnız betimseldir ve D-067 hesabı hâlâ blokludur.
- İlk 10u sonuç: `ob-netdelay-500m-normal-10u-001` geçerli tamamlandı; run-level
  üst-kuyruk `612,248ms`, coverage 60/60 ve manifestation null. Tek maksimum frozen
  eşiği aşsa da üç ardışık ihlal yoktur. Uygunluk 10u `1/3`, 15u `2/3`; karar blokludur.

## D-071 - 10u ikinci normal preflight invalid ve readiness tanı sınırı

- Durum: **Kabul edildi; kullanıcı 2026-08-27'de yalnız ayrı no-fault base readiness/stability tanısını onayladı; replacement yetkisiz**
- Öneri: `ob-netdelay-500m-normal-10u-002`, base deployment availability warm-up
  öncesi timeout verdiği için geçersizdir; 10u sayacına veya headroom hesabına girmez
  ve ID tekrar kullanılmaz. Timeout, probe, kaynak, workload, topoloji veya bilimsel
  eşikler gevşetilmez. Yeni ID'li replacement öncesinde recommendationservice için
  ayrı no-fault readiness tanısı veya fresh stability kanıtı gerekir.
- Gerekçe: Read-only canlı gözlem `0/1`, CrashLoopBackOff, altı restart ve bir saniyelik
  probe timeout'ları gösterdi; ancak bu gözlem runner tarafından mühürlenmediğinden
  kesin kök neden sayılamaz. Aynı koşuyu körlemesine yinelemek host/service kararsızlığını
  bağımsız normal değişkenliğiyle karıştırabilir.
- Alternatifler: Deployment timeout'unu artırmak, probe/resources değiştirmek, aynı ID'yi
  yeniden kullanmak veya koşuyu eksik kanıtla geçerli saymak reddedildi.
- Fayda: Mentor health-path ve fresh-readiness kapıları korunur; operational failure
  akademik normal dağılıma sızmaz.
- Bedel ve sınırlılık: Toplama sırası gecikir. Tanı sonucu bilimsel sözleşme değişikliği
  gerektirirse ayrıca açık araştırma kararı gerekir.
- Uygulama kararı: Benzersiz `ob-network-base-readiness-001`, mevcut base manifest ve
  10u workload bağı değişmeden; proxy/resource overlay ve toxic olmadan yürütülür.
  Mevcut 900 sn deployment availability bütçesi sırasında 5 sn cadence ile convergence,
  Available sonrasında 180 sn / 5 sn sabit UID/server Ready/restart gözlemi toplar.
  Alternatif olarak workload'u kapatmak reddedildi; arızanın görüldüğü base koşulunu
  hafifleterek daha az ilgili kanıt üretirdi. Tek snapshot da geçici restartları kaçıracağı
  için reddedildi. Sonuç yalnız `fresh_base_stability_supported/not_supported` tanısıdır;
  dataset/headroom girdisi veya nedensel kök neden değildir.

## D-072 - İlk D-071 diagnostic preflight invalid ve aynı koşullu replacement

- Durum: **Kabul edildi operasyonel geçerlilik düzeltmesi; D-071 bilimsel sınırı değişmez**
- Karar: `ob-network-base-readiness-001`, Docker Linux engine yokken Minikube ve
  Kubernetes başlamadan invalid/incomplete kapanır; ID kullanılmaz. Dört dosyalık
  diagnostic seal/offline replay ve host `0/0/0` korunur. Bitişik PowerShell `throw`
  tokenization düzeltilip regresyon testiyle yasaklanır. Docker engine readiness
  canlıdan önce ayrıca doğrulanır; aynı 900/5 + 180/5 D-071 koşulları yeni benzersiz
  `ob-network-base-readiness-002` ile yürütülür.
- Gerekçe: `001` recommendationservice readiness hakkında gözlem üretmedi. Aynı ID'yi
  kullanmak provenance'ı; engine hazır değilken tekrar denemek fail-closed preflight'ı
  ihlal eder. Hata aktarım kusuru mühürlü artifact'ı bozmadı fakat kesin hata sınıfını
  runner çıktısında maskeledi.
- Alternatifler: `001`i yeniden kullanmak, Docker yokluğunu service instability saymak,
  tanı süresi/topoloji/workload'u değiştirmek veya mühürlü girişimi silmek reddedildi.
- Fayda: Altyapı önkoşulu service readiness sonucundan ayrılır; erken başarısızlık da
  yeniden oynatılabilir kalır.
- Bedel ve sınırlılık: Ayrı commit ve yeni diagnostic ID gerekir. Docker readiness
  sonraki Kubernetes kararlılığını garanti etmez; `002` bütün tanı kapılarından geçmelidir.
- Uygulama sonucu (2026-08-28): Docker Engine `29.7.2`, contract testi ve `WhatIf`
  geçti; ancak Minikube `K8S_APISERVER_MISSING` ile kapandı ve API server süreci hiç
  oluşmadı. Deployment, workload ve recommendationservice gözlemi başlamadı; fault ve
  bilimsel pencere false kaldı. Cluster stopped, host `0/0/0` ve dört çekirdek dosyanın
  SHA-256 seal/offline replay'i geçti. `002` invalid/incomplete korunur ve yeniden
  kullanılmaz. Bu operasyonel sonuç yeni replacement veya üçüncü tanı kararı vermez.

## D-073 - Stale Minikube state için izole clean-bootstrap tanısı

- Durum: **Kabul edildi; kullanıcı 2026-08-28'de yalnız faultsuz Kubernetes bootstrap tanısını onayladı; application/replacement/fault yetkisiz**
- Karar: Benzersiz `ob-k8s-bootstrap-001`, eski `p0-online-boutique` container/volume/log
  metadata'sını koruduktan sonra yalnız bu profile'ı siler; container ve volume yokluğunu
  doğrular. Aynı Docker + Kubernetes v1.34.0 + 4 CPU + 6144 MiB + 32 GiB + containerd
  sözleşmesiyle temiz profile başlatır ve 180/5 saniye host/kubelet/apiserver/kubeconfig
  kararlılığı toplar. Uygulama manifesti, workload, toxic veya fault uygulanmaz.
- Gerekçe: `002` sırasında profile/SSH state'i 28 Ağustos, persistent `/var` volume ve
  kubeadm/kubelet state'i 15 Temmuz tarihliydi; disk/inode baskısı yoktu ve hiçbir
  control-plane containerı oluşmadı. Stale-state karışımı en güçlü test edilebilir
  hipotezdir fakat salt zaman eşleşmesi nedensellik kanıtı değildir.
- Alternatifler: Volume'u kanıtsız silmek, aynı stale profile'ı yeniden başlatmak,
  Kubernetes sürümü/kaynakları değiştirmek veya doğrudan application/normal run
  başlatmak reddedildi.
- Fayda ve sınırlılık: Temiz-bootstrap karşılaştırması altyapı önkoşulunu uygulamadan
  ayırır. Tek pozitif sonuç stale state'i destekler fakat eşzamanlı temiz rootfs/profile
  etkilerinden dolayı tek nihai nedeni kanıtlamaz; sonuç Dataset v1/D-067 dışıdır.
- Uygulama sonucu: Exact profile silme sonrası container/volume yokluğu geçti. Aynı
  v1.34.0/4 CPU/6144 MiB/32 GiB/containerd sözleşmesindeki clean bootstrap başarılı;
  180/5 saniyede `30/30` host+kubelet+apiserver `Running`, kubeconfig `Configured` oldu.
  Host `0/0/0`, semantic verifier, cluster stop ve 12/12 SHA replay geçti. Sonuç stale
  karışık Minikube state hipotezini destekler fakat volume'u tek neden yapmaz; application,
  recommendationservice readiness, replacement veya fault yetkisi üretmez.

## D-074 - Clean bootstrap sonrası değişmeyen base readiness replacement ön-kaydı

- Durum: **Kabul edildi ön-kayıt; kullanıcı 2026-08-28'de yalnız hazırlık işlemlerini
  onayladı; canlı diagnostic, normal replacement ve fault yetkisiz**
- Karar: `ob-network-base-readiness-002`, application başlamadan invalid kapandığı ve
  D-073 aynı cluster sözleşmesinde clean bootstrap'ı desteklediği için yeni benzersiz
  `ob-network-base-readiness-003` aynı D-071 application koşullarıyla ön-kaydedilir.
  Mevcut base manifest + `ob-default-10u-1r-v1`, overlay/toxic yokluğu, 900/5 convergence,
  Available sonrası 180/5 sabit UID/server Ready/restart, host RecordId, cluster stop,
  semantic verifier ve seal/replay kapıları değişmez.
- Gerekçe: D-073 yalnız Kubernetes önkoşulunu sınadı; recommendationservice readiness
  boşluğu hâlâ açıktır. Doğrudan normal run bu operasyonel kararsızlığı D-067 normal
  dağılımıyla karıştırabilir.
- Alternatifler: Doğrudan replacement normal run; aynı `002` ID'sini kullanmak; timeout,
  probe, resource, topology veya workload'u değiştirmek; clean bootstrap'ı application
  kanıtı saymak reddedildi.
- Fayda: Altyapı bootstrap kanıtı ile application convergence/stability kanıtını ayrı,
  falsifiable katmanlarda tutar ve invalid kanıtı değiştirmeden eksik gözlemi hedefler.
- Bedel ve sınırlılık: Ayrı commit/merge ve canlı runtime onayı gerekir. Başarı yalnız
  `fresh_base_stability_supported` tanısıdır; Dataset v1, D-067 headroom, bağımsız incident,
  replacement normal veya fault yetkisi üretmez ve `10u 1/3`, `15u 2/3` sayımını değiştirmez.

## D-075 - Üçüncü base-readiness girişiminin Kubernetes preflight'ında invalid kapanışı

- Durum: **Kabul edildi operasyonel geçerlilik kaydı; sonraki tanı/replacement kararı açık**
- Sonuç: Canonical `bb98f28` üzerinde Docker `29.7.2`, iki contract testi ve `WhatIf`
  geçti. `ob-network-base-readiness-003` Minikube API server süreci altı dakika içinde
  hiç oluşmadığı için `K8S_APISERVER_MISSING/minikube_start_failed` ile invalid/incomplete
  kapandı; ID yeniden kullanılmaz. Deployment, 10u workload, convergence ve stability
  gözlemi başlamadı; fault ve bilimsel pencere false kaldı.
- Kanıt: Cluster stopped, RecordId host farkı `0/0/0`, dört çekirdek dosya semantic scope
  ve SHA-256 offline replay ile korundu. Readiness observation/assessment oluşmadığından
  recommendationservice sınıflandırması yoktur.
- Yorum sınırı: Sonuç D-073'ün tarihsel clean-bootstrap kanıtını geriye dönük geçersiz
  kılmaz; tek kök neden, application instability veya network-delay etkisi kanıtlamaz.
  D-067 15u `2/3`, 10u `1/3` kalır. Timeout/probe/resource/topology/workload/eşik
  değiştirilmedi; yeni diagnostic, normal replacement veya fault otomatik yetkili değildir.

## D-076 - Minikube state-root provenance ve stopped-profile postmortem

- Durum: **Tamamlandı geçerli read-only operasyonel kanıt; dataset/headroom dışı**
- Karar: Yeni benzersiz `ob-minikube-state-postmortem-001`, D-075 sonrası durmuş exact
  profile için `env.ps1` öncesi dış ve sonrası resolved `MINIKUBE_HOME` değerlerini,
  repository-local expected absolute root'u, container/volume inspect, profile config,
  host-side `lastStart`, Docker ve Minikube last-start loglarını read-only toplar.
- Gerekçe: Aynı `p0-online-boutique` adı iki host-side state-root'ta bulunabilir. D-075
  öncesindeki manuel status kontrolü `Documents/Makale` kökünü sorgularken runner
  repository-local kökü kullandı; profile adı tek başına provenance kanıtı değildir.
- Fail-closed kapılar: Resolved root beklenen canonical path ile eşleşmezse, Docker hazır
  değilse, exact profile/container yoksa veya container running ise artifact oluşmadan
  durur. Runtime içinde profile/container/cluster start/delete/restart/rm ve application,
  workload, proxy/toxic/fault işlemleri yasaktır.
- Alternatifler: Doğrudan `base-readiness-004`, mevcut failure state'ini silip clean
  bootstrap tekrarı, dış root'u örtük kabul etmek veya stopped container'ı journal için
  başlatmak reddedildi; bunlar sırasıyla kararsızlığı normal veriye taşır, kanıtı yok eder,
  provenance'ı belirsiz bırakır veya read-only sınırı bozar.
- Fayda ve sınırlılık: Mevcut failure state'i değiştirmeden state-root bağını makine-
  doğrulanır yapar ve erişilebilir postmortem kanıtı mühürler. Stopped container başlatılmadan
  live kubelet/containerd journal alınamaz; çıktı tek kök neden, Dataset/D-067/incident,
  profile delete/bootstrap retry/application/replacement/fault yetkisi değildir.
- Gerçekleşen sonuç: `ob-minikube-state-postmortem-001`, canonical `8f88f70` revisionında
  repository-local resolved/expected root eşitliğiyle tamamlandı. Docker Engine `29.7.2`,
  exact container `exited`, restart `0`, `OOMKilled=false`, exit code `130`; exact aynı adlı
  volume, profile config ve `lastStart` kaynakları mevcuttu. Minikube last-start kanıtı
  `K8S_APISERVER_MISSING` ve `apiserver process never appeared` sonucunu yeniden gösterdi.
  Profile/container/cluster/application/workload/fault başlatılmadı veya değiştirilmedi;
  semantic verifier ve 9/9 SHA-256 offline replay geçti.
- Yorum sınırı: Bu kanıt D-075'in hangi repository-local state root/container/volume/log
  kümesine ait olduğunu doğrular ve API server yokluğuyla uyumludur. Stopped-container
  postmortem canlı journal sağlamadığı için exit `130`, volume varlığı veya log hata sayıları
  tek başına benzersiz kök neden değildir. D-067 sayımı 15u `2/3`, 10u `1/3` kalır.

## D-077 - D-076 native stdout/stderr/exit-code izolasyonu

- Durum: **Kabul edildi tooling düzeltmesi; D-076 kimliği/koşulları değişmez, runtime yetkisiz**
- Karar: İlk D-076 runtime çağrısı Docker kapalıyken artifact oluşturmadan durdu; ancak
  Windows PowerShell 5.1 native stderr'i `NativeCommandError` olarak terminating yükseltti
  ve beklenen `docker_engine_not_ready` sınıfına ulaşılmadı. Genel
  `Invoke-NativeCommandCapture` helper'ı stdout, stderr ve exit code'u ayrı geçici
  dosyalardan döndürür; D-076 Docker preflight/inspect/log yolları buna bağlanır.
- Gerekçe: Artifact-free fail-closed davranış korunsa da hata taksonomisinin runtime'a göre
  değişmesi makine doğrulamasını ve kullanıcıya açıklamayı bozar. Native stderr, payload
  veya PowerShell error stream'i olarak yorumlanmamalıdır.
- Alternatifler: Docker stderr'ini bastırmak kanıt kaybı; `$ErrorActionPreference` gevşetmek
  geniş kapsamlı hata saklama; ilk çağrıyı invalid diagnostic saymak artifact/manifest
  oluşmadığı için yanlış provenance olurdu.
- Fayda ve sınırlılık: Success-with-stderr ve nonzero-with-stderr fixture'ları iki PowerShell
  runtime'ında aynı sonucu verir; Docker kapalıysa kontrollü kapı korunur. Düzeltme Docker'ı
  başlatmaz, postmortem ID'sini tüketmez ve profile/bootstrap/application yetkisi vermez.
- D-079 hazırlık doğrulaması: Caller `-WhatIf` tercihi helper'ın `finally` temp cleanup'ını
  bastırabildiği için `Remove-Item -WhatIf:$false -Confirm:$false` olarak daraltıldı ve
  no-leak fixture eklendi. Bu yalnız helper'ın kendi iki geçici dosyasını temizler; hedef
  container/profile veya bilimsel koşula dokunmaz. D-079 `Capture` çağrıları ayrıca yalnız
  allowlisted read-only inspect/log/journal komutları için yerel WhatIf izolasyonu kullanır.

## D-079 - Canlı Kubernetes bootstrap observability tanısı ön-kaydı

- Durum: **Tamamlandı; geçerli operasyonel tanı kanıtı, Dataset/D-067 dışı**
- Karar: Yeni benzersiz `ob-k8s-bootstrap-observe-001`, D-076 ile provenance'ı kapanan
  repository-local durmuş profile'ı silmeden, değişmeyen Docker/v1.34.0/4 CPU/6144 MiB/
  32 GiB/containerd sözleşmesiyle başlatma çağrısı sırasında 420/5 saniyelik container ve
  control-plane process gözlemi toplar. Container live olursa stop öncesinde kubelet,
  containerd ve CRI kanıtı yakalanır; her sonuçta start stdout/stderr, last-start log,
  container inspect, RecordId host sınırı, semantic verifier ve SHA replay zorunludur.
- Gerekçe: D-076 doğru state root/container/volume/log kümesini doğruladı fakat stopped
  container live journal vermedi. D-073'ü yeniden clean-bootstrap olarak tekrarlamak veya
  application readiness/normal replacement çalıştırmak bu canlı bilgi açığını kapatmaz.
- Alternatifler: Doğrudan `10u` replacement normal run yüksek invalid-run riski nedeniyle;
  yeni clean delete/bootstrap D-073'ü tekrar edip preserved failure state'ini yok edeceği
  için; probe/resource/topology/eşik değişikliği farklı bilimsel değişken yaratacağı için
  reddedildi.
- Geçerlilik ve yorum sınırı: Exact container başlangıçta stopped değilse, Git kirliyse,
  artifact varsa veya Docker hazır değilse artifact öncesi fail-closed durur. Başarı,
  live-evidence failure, live container oluşmadan failure ve 420 saniyelik client timeout
  önceden tanımlı betimsel sınıflardır. Profile sonunda stop edilir; delete, application,
  workload, proxy/toxic ve fault yasaktır. Çıktı tek kök neden, Dataset/D-067/incident,
  application veya replacement normal yetkisi değildir; D-067 15u `2/3`, 10u `1/3` kalır.
- Gerçekleşen sonuç: Canonical `92fda127187dffdb82cff3ebd2c2975585b36c23`
  revisionında 58 process örneği ve live container gözlemi üretildi. Minikube
  `K8S_APISERVER_MISSING` ile kapandı; kubelet yaklaşık saniyelik restart döngülerinde
  `/etc/kubernetes/bootstrap-kubelet.conf` dosyasını bulamadığını bildirdi ve hiçbir
  control-plane container'ı gözlenmedi. Exact profile capture sonrasında stopped,
  container `OOMKilled=false`, host RecordId sınırı `0/0/0`, semantic verifier ve 13/13
  SHA replay geçti. Bu, API-server yokluğundan önceki yakın mekanizmayı daraltır; dosyanın
  neden üretilmediğini veya benzersiz kök nedeni kanıtlamaz.
- Kanıt sınırlamaları: Runner `start_exit_code=null` kaydetti. Ayrıca mevcut `crictl`
  sürümünde argüman sırası nedeniyle CRI capture container listesi yerine help çıktısı
  üretti. Kubelet/containerd/Minikube günlükleri ile container process örnekleri korunmuş
  ve semantic contract geçmiştir; fakat bu iki kanal gelecekte ayrı bir tooling düzeltmesi
  gerektirir ve mevcut kanıttan daha güçlü nedensel sonuç çıkarılamaz.

## D-080 - D-079 non-interactive ShouldProcess giriş düzeltmesi

- Durum: **Kabul edildi tooling düzeltmesi; D-079 kimliği ve koşulları değişmez**
- Karar: İlk D-079 runtime çağrısı artifact ve Minikube mutationı öncesinde
  `ConfirmImpact='High'` nedeniyle GUI'siz PowerShell hostunda `ShouldProcess` null-reference
  ile durdu. Mandatory `ExecutionApproved` aynen korunarak yalnız `ConfirmImpact='Low'`
  seçilir; `-WhatIf` davranışı ve çift-runtime fixture zorunlu kalır.
- Gerekçe: `ExecutionApproved` kullanıcı yetkisini, `ShouldProcess` dry-run davranışını temsil
  eder. Non-interactive otomatik prompt bilimsel veya güvenlik kapısı değildir ve daha önce
  D-057'de aynı mekanizma doğrulanmıştır.
- Alternatifler: `ShouldProcess`i kaldırmak dry-run yüzeyini; yüksek impact'i koruyup hosta
  özgü confirmation bayrağı istemek tekrarlanabilir entrypoint'i bozar. Seçilen değişiklik
  runtime, kaynak, süre, profile, ölçüm veya yorum sınırını değiştirmez.
- Doğrulama sınırı: İlk çağrı artifact oluşturmadı ve ID tüketilmedi. Canonical merge ve
  aynı açık runtime kapsamı sonrasında `ob-k8s-bootstrap-observe-001` yeniden yürütülebilir;
  application/workload/fault yetkisi oluşmaz.

## D-081 - Preserved bootstrap state-consistency tanısı ön-kaydı

- Durum: **Kabul edildi tooling/ön-kayıt; runtime ayrıca onay-gated**
- Karar: Yeni benzersiz `ob-k8s-bootstrap-state-consistency-001`, D-079'un preserved
  stopped profile koşullarını değiştirmeden Minikube existing-config marker'larını,
  bootstrap/kubelet kubeconfig'lerini, control-plane manifestlerini, etcd state'ini ve
  eski/yeni kubeadm yapılandırmasını first-live/final-live sınırlarında kaydeder. Minikube
  subprocess exit code null olamaz; exact CRI sürümü ile gerçek `crictl ps -a` çıktısı,
  journal, stop, host, semantic verifier ve SHA replay zorunludur.
- Gerekçe: D-079, üç marker mevcutken değişmeyen kubeadm config nedeniyle reconfiguration
  yolunun atlanması ve eksik `bootstrap-kubelet.conf` ile kubelet'in başlatılması zincirini
  destekledi; ancak state tutarsızlığının ilk oluşumunu ve iki tooling kanalını kapatmadı.
- Alternatifler: Clean delete/bootstrap preserved state'i yok eder; application readiness ve
  replacement normal bu altyapı sorusunu çözmez; mevcut D-079'u yeniden kullanmak immutable
  kimlik kuralını bozar.
- Sınırlar: v1.34.0/4 CPU/6144 MiB/32 GiB/containerd, 420/5 ve profile değişmez. Delete,
  application, workload, proxy/toxic, fault ve bilimsel pencere yasaktır. Çıktı tek kök neden,
  Dataset/D-067/incident veya replacement yetkisi değildir; D-067 15u `2/3`, 10u `1/3` kalır.
- Gerçekleşen runtime: Canonical `934ca0713fb2d32a13aabf703fd4d211c5bd8f11`
  revisionında ilk live inspect parse beklenen `State` alanını üretmedi; first-live state
  snapshot ve assessment oluşmadan fail-closed durdu. Minikube child redirect dosyasını ilk
  seal anında kilitledi; process kapanınca 7/7 SHA replay geçti. Profile stopped, host `0/0/0`.
  Run invalid/incomplete, ID kapalıdır; D-081 sorusu ve iki tooling sınırı açık kalır.

## D-082 - D-081 inspect-shape ve child-process kapanış düzeltmesi

- Durum: **Kabul edildi tooling düzeltmesi ve replacement ön-kaydı; runtime ayrıca onay-gated**
- Karar: Yeni benzersiz `ob-k8s-bootstrap-state-consistency-002`, `001` ile aynı profile,
  v1.34.0/4 CPU/6144 MiB/32 GiB/containerd ve 420/5 sözleşmesini korur. İlk inspect capture
  parse öncesi yazılır; tek nesne ve nonempty `State.Status` zorunludur. Minikube child process
  stop/wait/refresh/dispose ile kapatılmadan stop/seal aşamasına geçilemez.
- Gerekçe: `001` inspect şekli kanıtlanmadan property erişiminde durdu ve redirect handle
  kapanmadan ilk seal denendi. Pozitif/negatif inspect fixture'ları ile nonzero-exit/handle-
  release subprocess fixture'ı iki sınırı makine-doğrulanır kapatır.
- Sınırlar: State ölçümleri, CRI, host ve yorum sözleşmesi değişmez. Delete/reset, application,
  workload, proxy/toxic, fault ve Dataset/D-067 yasaktır. `001` invalid kalır; canonical merge
  runtime yetkisi değildir ve `002` tek kök neden veya replacement normal yetkisi vermez.
- Runtime sonucu: Canonical `79e7914` üzerindeki `002`, start exit `105` ve 77 gözlemle live
  container/CRI/K8S_APISERVER_MISSING kanıtı topladı; fakat iki zorunlu state capture shell parse
  hatasıyla `exit_code=2` ve boş stdout üretti. Verifier dosya varlığını başarı sanıp bu
  hatayı yakalamadı; `R` helper adı da PowerShell history aliasıyla çakıştı. Sonuç
  **invalid/incomplete**, ID kapalı ve state-consistency sorusu açıktır. Profile/container
  stopped, OOMKilled=false, host `0/0/0`, 17/17 SHA replay geçti. Yeni replacement yoktur.

## D-083 - D-082 state-capture ve semantic-verifier tooling kapanışı

- Durum: **Kabul edildi tooling düzeltmesi; yeni diagnostic/runtime yok**
- Karar: Native capture, her argümanı Windows command-line kurallarıyla ayrı kaçır; state
  capture runner içinde `exit_code=0`, nonempty stdout ve dokuz preregistered path satırını
  zorunlu kılar. Verifier helper'ı alias-safe ad kullanır ve aynı semantiği bağımsız denetler.
- Gerekçe: D-082'de `Start-Process -ArgumentList`, boşluk içeren `sh -c` programını
  parçaladı; dosya-varlığı denetimi boş/failed capture'ı yanlış başarı saydı ve `R`
  helper'ı PowerShell history aliasıyla çakıştı.
- Alternatifler: Yalnız shell metnini elle quote etmek dar ve kırılgan; yalnız verifier'ı
  düzeltmek hatalı capture'ı runtime'da geç durdurur; mevcut artifact'i yeniden yorumlamak
  prospektiflik ve immutability'yi ihlal eder. Katmanlı runner+verifier kapısı seçildi.
- Trade-off ve sınır: Ortak native helper değişikliği daha geniş regresyon alanı yaratır;
  bu nedenle PowerShell 5.1/7, complex-argument, failed-capture ve sealed-invalid fixture'ları
  zorunludur. `001`/`002` invalid kalır; yeni ID, runtime veya bilimsel sonuç yetkisi yoktur.

## D-084 - State-consistency 003 replacement preregistration

- Durum: **Kabul edildi preregistration; runtime ayrı onay-gated**
- Karar: Yeni benzersiz `ob-k8s-bootstrap-state-consistency-003`, `001/002` ile aynı preserved
  profile, v1.34.0/4 CPU/6144 MiB/32 GiB/containerd ve 420/5 koşullarını korur. D-083 native
  argument, inspect, process-close ve runner+verifier state semantik kapıları zorunludur.
- Gerekçe: D-082 bilimsel soruyu yanıtlamadan tooling nedeniyle invalid oldu; D-083 kusurları
  offline ve iki PowerShell runtime'ında falsifiable olarak kapattı. Yeni kimlik immutability'yi
  korurken aynı sorunun prospektif testine izin verir.
- Alternatifler: `002`yi yeniden kullanmak reddedilir; clean bootstrap/application readiness
  state-consistency sorusunu değiştirir; yalnız offline log yeniden yorumu eksik iki state
  boundary'sini geri getiremez. Koşulları değişmeyen replacement seçildi.
- Trade-off ve sınır: Bir ek operasyonel başlatma maliyeti vardır ve sonuç benzersiz kök neden
  kanıtlamaz. Delete/reset, application, workload, proxy/toxic, fault, Dataset v1 ve D-067
  yasaktır. Merge runtime yetkisi değildir.
- Runtime sonucu: Canonical `168bff3` üzerindeki `003`, 79 sample ve start exit `105` ile
  tamamlandı. İlk/final live boundary'de flags/config/etcd marker'ları ile aynı hashli eski/yeni
  kubeadm YAML present; bootstrap/kubelet conf ve apiserver/etcd manifestleri missing kaldı.
  Minikube existing-config restart'ı seçti, reconfiguration gerekmiyor dedi; CRI listesi boş,
  kubelet missing bootstrap kaydı 470 ve final K8S_APISERVER_MISSING oldu. Profile/container
  stopped, OOMKilled=false, host `0/0/0`, semantic verifier ve 17/17 SHA replay geçti.
- Yorum sınırı: Sonuç **geçerli operational diagnostic** olarak partial-state tutarsızlığını
  iki boundary'de kanıtlar; dosyaların ne zaman/neden kaybolduğunu veya tek kök nedeni kanıtlamaz.
  ID kapalıdır; clean bootstrap/application/replacement/fault yetkisi ve D-067 değişikliği yoktur.

## D-085 - Clean-bootstrap recovery preregistration

- Durum: **Kabul edildi preregistration; profile delete ve runtime ayrı onay-gated**
- Karar: Yeni benzersiz `ob-k8s-bootstrap-recovery-001`, immutable D-084 kanıtı korunduktan
  sonra D-073'ün exact-profile delete, yokluk doğrulaması ve değişmeyen
  v1.34.0/4 CPU/6144 MiB/32 GiB/containerd/180/5 clean-bootstrap sözleşmesini kullanır.
- Gerekçe: D-084 partial existing-state mekanizmasını gösterdi; clean reconstruction'ın aynı
  ortamı operasyonel olarak geri getirip getirmediği ayrı ve falsifiable bir sorudur.
- Alternatifler: Preserved state üzerinde bir başka gözlem aynı mekanizmayı tekrarlar; doğrudan
  application readiness bootstrap recovery kanıtını deployment değişkenleriyle karıştırır;
  normal/fault run'a dönmek geçilmemiş altyapı kapısını atlar. İzole clean bootstrap seçildi.
- Trade-off ve sınır: Exact profile silme geri döndürülemez runtime state değişikliğidir ve ayrı
  açık onay ister. Başarı state'in nasıl bozulduğunu veya tek kök nedeni kanıtlamaz. Application,
  workload, proxy/toxic, fault, Dataset v1, D-067 ve incident sayımı kapsam dışıdır; merge runtime
  veya delete yetkisi değildir.
- Runtime sonucu: Canonical `82f7faf` üzerinde exact delete/yokluk geçti; değişmeyen clean
  bootstrap tamamlandı ve 31/31 sample sağlıklıydı. Bir node Ready, 8/8 kube-system pod Running;
  profile stopped, container exit 130/OOMKilled=false, host `0/0/0`, semantic verifier ve 12/12
  SHA replay geçti. Sonuç geçerli operational recoverability kanıtıdır; origin veya benzersiz
  kök neden kanıtı değildir. ID kapalı, D-067 değişmez.

## D-086 - D-085 sonrası application readiness/stability diagnostic ön-kaydı

- Durum: **Kabul edildi preregistration; kullanıcı 2026-08-31'de yalnız repository
  hazırlığını onayladı, runtime yetkisiz**
- Karar: Yeni benzersiz `ob-network-base-readiness-004`, kapalı D-075 `003` kimliğini
  yeniden kullanmadan, D-085 clean-bootstrap recovery sonrasında eksik kalan
  recommendationservice application readiness/stability gözlemini toplamak üzere
  D-071/D-074 sözleşmesini değişmeden kullanır: base manifest + `ob-default-10u-1r-v1`,
  overlay/toxic yok, 900/5 convergence ve Available sonrası 180/5 sabit UID/server
  Ready/restart, host, stop, semantic verifier ve seal/replay.
- Gerekçe: D-085 Kubernetes recoverability'yi destekler fakat application deployment
  katmanını sınamaz. Doğrudan D-067 normal replacement, bu operasyonel boşluğu normal
  dağılım kanıtıyla karıştırır.
- Alternatifler: `003` ID'sini yeniden kullanmak; clean bootstrap'ı application kanıtı
  saymak; doğrudan replacement normal çalıştırmak; timeout/probe/resource/topology/
  workload/eşik değiştirmek reddedildi.
- Fayda: Kubernetes bootstrap ve application convergence/stability katmanlarını ayrı,
  falsifiable kanıtlarla sınar.
- Trade-off ve sınır: Ayrı canonical merge ve sonrasında ayrı açık runtime onayı gerekir.
  Profile delete/reset kapsam dışıdır. Sonuç Dataset v1, D-067 headroom, incident,
  replacement normal veya fault yetkisi üretmez; D-067 15u `2/3`, 10u `1/3` kalır.
- Runtime sonucu: Canonical `64bfad6` üzerinde Kubernetes başladı; base kustomization'ın
  ignored worktree-local `p0-env/source/microservices-demo/kustomize/base` bağımlılığı
  bulunmadığından apply `base_apply_failed` ile kapandı. Application/workload/readiness
  başlamadı; profile stopped, container exit 130/OOMKilled=false, host `0/0/0` ve dört
  dosyalık seal/replay geçti. `004` invalid/incomplete ve kapalıdır; D-067 değişmez.

## D-087 - Worktree-local pinned source preflight ve application readiness replacement

- Durum: **Kabul edildi preregistration; kullanıcı 2026-09-01'de yalnız repository
  hazırlığını onayladı, source hazırlığı ve runtime yetkisiz**
- Karar: Yeni `ob-network-base-readiness-005`, D-086 `004` kanıtını değiştirmeden aynı
  D-071/D-074/D-086 application sözleşmesini kullanır. Tek prospektif teknik ek,
  cluster başlamadan önce `p0-env/source/microservices-demo` varlığı ve exact
  `5b3a712ab85ccb8f6f7cd5b720d36ba9a8d041eb` HEAD revision fail-closed kapısıdır.
- Gerekçe: `004` application davranışı nedeniyle değil, Git tarafından izlenmeyen pinned
  runtime bağımlılığının izole worktree'de bulunmaması nedeniyle application öncesinde
  kapandı. Bu bağımlılık cluster start öncesinde doğrulanmazsa gereksiz mutable runtime
  ve tüketilmiş diagnostic kimliği oluşur.
- Alternatifler: `004` ID'sini kullanmak; ana checkout kaynağına örtük bağlanmak; kaynağı
  runner içinde indirmek/kopyalamak; base manifesti değiştirmek; timeout/probe/resource/
  topology/workload/eşik değiştirmek reddedildi.
- Fayda: Checkout taşınabilirliği ve pinned upstream provenance çalışma öncesinde bağımsız
  doğrulanır; eksik bağımlılık application instability ile karışmaz.
- Trade-off ve sınır: Kaynak hazırlığı ayrı, ağ erişimli ve değiştirici işlemdir; canonical
  merge bunu veya runtime'ı yetkilendirmez. Diğer application koşulları değişmez. Sonuç
  Dataset v1, D-067, incident, replacement normal veya fault yetkisi üretmez; D-067
  15u `2/3`, 10u `1/3` kalır.
- Runtime sonucu: Canonical `8c37880` ve exact source `5b3a712...` üzerinde source
  preflight, Kubernetes start ve base apply geçti. İlk readiness snapshot'ında erken
  container status nesnesinde `containerID` bulunmadığından direct StrictMode erişimi
  fail-closed durdu. Base + 10u uygulandı fakat observation/assessment oluşmadı; profile
  stopped, exit 130/OOMKilled=false, host `0/0/0` ve dört dosyalık replay geçti. `005`
  invalid/incomplete ve kapalıdır; application sonucu ve D-067 değişikliği yoktur.

## D-088 - Erken pod optional-state uyumluluğu ve application readiness replacement

- Durum: **Kabul edildi preregistration; kullanıcı 2026-09-01'de yalnız repository
  hazırlığını onayladı, runtime yetkisiz**
- Karar: Yeni `ob-network-base-readiness-006`, D-087 `005` kanıtını değiştirmeden aynı
  application sözleşmesini kullanır. Pod snapshot dönüşümü eksik `conditions`,
  `containerStatuses` ve `containerID` alanlarını null/gözlenmemiş olarak korur. Pending
  pod ve containerID'siz ContainerCreating fixture'ları deterministic kapıdır.
- Gerekçe: Kubernetes erken lifecycle'da optional alanları henüz üretmeyebilir; bunların
  eksikliği runner hatası değil observation verisi olmalıdır. Ancak eksik alanı Ready veya
  stabil saymak yanlış pozitif üretir; mevcut sınıflandırma kapıları değişmeden kalır.
- Alternatifler: `005` ID'sini kullanmak; StrictMode'u kapatmak; eksik alanlara başarılı
  varsayılan vermek; ilk örnekleri atmak; timeout/probe/resource/topology/workload/eşik
  değiştirmek reddedildi.
- Fayda: Erken pod geçişleri kanıt kaybı veya false success oluşturmadan gözlenebilir;
  application readiness/stability sorusu aynı ölçütlerle sınanır.
- Trade-off ve sınır: Optional alan yokluğu nedenini açıklamaz ve null observation başarı
  değildir. Pinned source ve diğer D-087 koşulları değişmez. Canonical merge runtime
  yetkisi değildir; sonuç Dataset v1, D-067, incident, replacement normal veya fault
  yetkisi üretmez. D-067 15u `2/3`, 10u `1/3` kalır.
- Runtime sonucu: Canonical `fc180c8` üzerinde availability, 60 observation ve 32 stability
  sample tamamlandı; tek UID, restart `0`, bütün stability sample'larında server Ready ve
  bad state false ile assessment `fresh_base_stability_supported` üretti. Ancak semantic
  verifier case-insensitive `$host`/`$Host` çakışmasında durdu; runner child nonzero exit'i
  kontrol etmeden seal ve `completed` marker'ına devam etti. Zorunlu verifier geçmediği için
  `006` invalid/incomplete ve kapalıdır. Profile stopped, exit 137/OOMKilled=false, host
  `0/0/0`, 13-file replay geçti; olumlu assessment yalnız tanısaldır, D-067 değişmez.

## D-089 - Semantic verifier alias/exit-code kapanışı ve application readiness replacement

- Durum: **Kabul edildi preregistration; kullanıcı 2026-09-01'de yalnız repository
  hazırlığını onayladı, runtime yetkisiz**
- Karar: Yeni `ob-network-base-readiness-007`, D-088 `006` kanıtını invalid olarak korur
  ve aynı application sözleşmesini yalnız iki teknik kapanışla tekrarlar: verifier host
  kanıtı alias-safe `$hostEvidence` değişkeninde tutulur; runner child verifier nonzero
  exit code'unu seal sonrası `semantic_verifier_failed` olarak reddeder ve `completed`
  marker'ı üretemez. Sentetik valid fixture PS5.1/7'de geçmelidir.
- Gerekçe: Assessment içeriği olumlu olsa da preregistered verifier'ın çalışmaması valid
  lifecycle'ı engeller. Child process başarısızlığını yutmak runner success'ini semantic
  success'ten ayıramaz hale getirir.
- Alternatifler: `006`yı post-hoc valid saymak; `$Host` çakışmasını yalnız belgelemek;
  exit code'u göz ardı etmek; verifier'ı kaldırmak; eşik/timeout/workload değiştirmek
  reddedildi.
- Fayda: Runner success yalnız semantic verifier gerçekten geçtiğinde üretilebilir;
  PowerShell sürümleri arasında alias güvenliği deterministik sınanır.
- Trade-off ve sınır: `006` olumlu tanısal observation'ları korunur fakat valid sayılmaz.
  Diğer D-088 koşulları değişmez. Canonical merge runtime değildir; sonuç Dataset v1,
  D-067, incident, replacement normal veya fault yetkisi üretmez. D-067 15u `2/3`,
  10u `1/3` kalır.
- Runtime sonucu: Canonical `9c6feb9` üzerinde source/start/base + 10u, optional-state,
  convergence, stability, host, alias-safe semantic verifier ve 13-file replay geçti.
  Availability ve toplam 40 observation sonrası assessment 33 stability sample, tek UID,
  sabit restart `2`, all Ready ve bad state false ile `fresh_base_stability_supported`
  üretti. İki restart convergence öncesi/sırasındaydı; stability penceresinde yenisi yoktu.
  Profile stopped, exit 137/OOMKilled=false ve host `0/0/0`. `007` geçerli operasyonel
  diagnostic olarak kapalıdır; D-067 ve bilimsel yetkiler değişmez.

## D-090 - Geçerli D-089 application-readiness kanıtının immutable kapanışı

- Durum: **Tamamlandı; kullanıcı 2026-09-01'de yalnız repository kapanışını onayladı**
- Karar: `ob-network-base-readiness-007` 13-file sealed evidence, report ve canonical
  kayıtlarla geçerli Dataset-dışı operational diagnostic olarak korunur. Assessment'ın
  `fresh_base_stability_supported` yorumu yalnız Available-sonrası 180/5 sabitliktir;
  convergence sırasındaki iki restart açık sınırlama olarak tutulur.
- Gerekçe: Semantic verifier ve runner exit kapısı gerçekten geçti; D-089'ın zorunlu
  lifecycle zinciri tamamlandı. Restart zamanını gizlemek ise başlangıç kararlılığını
  olduğundan güçlü gösterirdi.
- Alternatifler: Yalnız `completed` marker'ına güvenmek; convergence restartlarını yok
  saymak; sonucu D-067 normal girdisi yapmak; doğrudan replacement normal/fault'a geçmek
  reddedildi.
- Fayda: Bootstrap recoverability ile application convergence/stability boşluğu ayrı ve
  yeniden oynatılabilir kanıtla kapanır.
- Trade-off ve sınır: Sonuç restart-free startup, unique root cause, overlay readiness,
  D-067 headroom, Dataset v1 veya incident kanıtı değildir. Yeni normal/fault, bilimsel
  karar ve runtime ayrıca onaylanır; D-067 15u `2/3`, 10u `1/3` kalır.

## D-091 - Geçersiz ikinci 10u yuvasının prospektif telafisi

- Durum: **Repository-only ön-kayıt; runtime yetkisiz**
- Karar: Geçersiz ve kapalı `ob-netdelay-500m-normal-10u-002` yalnız yeni
  `ob-netdelay-500m-normal-10u-004` ile, aynı donmuş D-067 koşullarında telafi edilir.
  Özgün randomize sıra değişmez; `10u-003` son yuva olarak korunur.
- Gerekçe: D-089/D-090 application stability boşluğunu Dataset-dışı kapattı; geçersiz
  run ID'yi yeniden kullanmadan D-067 koleksiyonuna dönmek için yeni immutable kimlik gerekir.
- Alternatifler: `10u-002`yi yeniden kullanmak, doğrudan `10u-003`e geçmek, eşiği/probe'u/
  süreyi/topolojiyi değiştirmek veya fault'a geçmek reddedildi.
- Fayda: Yalnız başarısız yuva prospektif ve makine-doğrulanabilir biçimde değiştirilir.
- Trade-off ve sınır: Ek uzun no-fault run gerekir. Başarı yalnız 10u sayacını `2/3` yapar;
  headroom hesabı, severity seçimi, Dataset v1 ve fault yetkisi üretmez. Merge de runtime değildir.

## D-092 - Geçersiz D-091 runtime kanıtının immutable korunması

- Durum: **Repository-only kapanış; disk temizliği/recovery/runtime yetkisiz**
- Karar: `ob-netdelay-500m-normal-10u-004`, canonical `2c85414` üzerinde base deployment
  sırasında Docker disk doluluğu ile eşzamanlı API kaybı sonrası invalid/incomplete kapatılır.
  Üç runner dosyası, invalid assessment ve report korunur; ID yeniden kullanılamaz.
- Gerekçe: Warm-up/baseline başlamadı; rollback başarısız, profile stop ve host-after
  doğrulanamadı. Bu eksikler geçerli normal run sınıflandırmasını imkansız kılar.
- Alternatifler: Aynı ID'yi tekrar etmek, host-after üretmek için sonucu sonradan tamamlamak,
  disk doluluğunu tek kanıtlanmış kök neden saymak veya 10u sayacına eklemek reddedildi.
- Fayda: Engine/API kaybı ve eksik kapanış silinmeden, bilimsel sayımlardan ayrı korunur.
- Trade-off ve sınır: Seal yalnız mevcut kanıt bütünlüğünü doğrular; profile/container
  durumunu, host sağlığını veya benzersiz nedeni doğrulamaz. D-067 10u `1/3`, 15u `2/3` kalır.

## D-093 - Disk-full sonrası clean-bootstrap recovery ön-kaydı

- Durum: **Repository-only preregistration; delete/runtime yetkisiz**
- Karar: Yeni `ob-docker-disk-recovery-001`, D-092'nin durmuş container/volume kanıtını
  koruyup exact profile delete/yokluk sonrası D-085'in değişmeyen system-only clean-bootstrap
  sözleşmesini kullanır. Profile mutasyonundan önce C: boş alanı en az `15 GiB` olmalıdır.
- Gerekçe: Docker engine yeniden erişilebilir ve profile stopped/exit 137/OOMKilled=false;
  preregistration öncesindeki yaklaşık 6,39 GB boş alan yeni disk tükenmesi riskini kapatmıyordu.
- Alternatifler: 10 GiB daha az güvenlik payı; 32 GiB sparse sanal disk nedeniyle aşırı
  muhafazakâr; existing profile start kalıcı D-092 state'ini application/workload ile
  karıştırabileceği için reddedildi.
- Fayda: Kapasite koşulu sonuçtan önce fail-closed ve bağımsız doğrulanabilir olur; temiz
  reconstruction yalnız system katmanını sınar.
- Trade-off ve sınır: 15 GiB ampirik bir arıza-olasılığı modeli değildir; operasyonel
  güvenlik payıdır. Merge delete/runtime yetkisi vermez; sonuç Dataset/D-067/fault kanıtı olmaz.
- Hazırlık sonucu: Ayrı onaylı Downloads temizliği sonrasında C: boş alanı yaklaşık
  `31,0 GiB` ölçüldü. Kapasite adayı hazırdır; runtime yine canonical merge ve ayrı exact
  profile delete/runtime onayı olmadan yürütülemez.

## D-094 - Geçerli disk-recovery kanıtının immutable kapanışı

- Durum: **Tamamlandı; repository-only kapanış onaylı**
- Karar: `ob-docker-disk-recovery-001` 12-file sealed evidence ve report ile geçerli,
  Dataset-dışı operational diagnostic olarak korunur. ID kapalı ve yeniden kullanılamaz.
- Gerekçe: 15 GiB pre-mutation kapasite, exact delete/yokluk, 31/31 system stability,
  node/kube-system, stop, host, semantic verifier ve SHA replay kapıları geçti.
- Alternatifler: Runner success'e tek başına güvenmek; sonucu D-067 normal girdisi saymak;
  disk-full'ü benzersiz kök neden ilan etmek veya doğrudan replacement normal/fault'a
  geçmek reddedildi.
- Fayda: Disk incident sonrası system-only clean reconstruction bağımsız ve replay edilebilir
  kanıtla kapanır.
- Trade-off ve sınır: Application/proxy/workload sınanmadı; sonuç D-067 10u `1/3`, 15u
  `2/3` sayımını değiştirmez ve yeni normal/fault yetkisi üretmez.

## D-095 - D-094 sonrası application readiness/stability yeniden doğrulaması

- Durum: **Kabul edildi preregistration; kullanıcı 2026-09-02'de yalnız repository
  hazırlığını onayladı, runtime yetkisiz**
- Karar: Yeni benzersiz `ob-network-base-readiness-008`, kapalı D-089/D-090 `007`
  kimliğini yeniden kullanmadan, D-094 clean reconstruction sonrasında application-level
  recommendationservice readiness/stability durumunu yeniden doğrulamak için D-089
  sözleşmesini değişmeden kullanır: pinned source, base manifest +
  `ob-default-10u-1r-v1`, overlay/toxic yok, 900/5 convergence ve Available sonrası
  180/5 sabit UID/server Ready/restart, host, stop, semantic verifier ve seal/replay.
- Gerekçe: D-094 system-only Kubernetes recoverability'yi doğruladı; fakat exact profile
  delete ve clean reconstruction sonrasındaki application/workload katmanını sınamadı.
  D-090 kanıtı önceki system state'e aittir. Doğrudan yeni D-067 normal replacement,
  bu operasyonel boşluğu bilimsel normal dağılımıyla karıştırır.
- Alternatifler: D-090'ı yeni reconstruction için yeterli saymak; `007`yi yeniden
  kullanmak; doğrudan replacement normal ön-kaydetmek; D-094 sonucunu Dataset/D-067
  girdisi saymak; timeout/probe/resource/topology/workload/disk gate veya bilimsel
  eşikleri değiştirmek reddedildi.
- Fayda: Yeniden oluşturulmuş Kubernetes system katmanı ile application convergence/
  stability katmanı ayrı ve falsifiable kanıtlarla bağlanır.
- Trade-off ve sınır: Ayrı canonical merge ve sonrasında ayrı açık runtime onayı gerekir.
  Profile delete/reset kapsam dışıdır. Sonuç Dataset v1, D-067 headroom, incident,
  replacement normal veya fault yetkisi üretmez; D-067 15u `2/3`, 10u `1/3` kalır.

## D-096 - D-095 checkout-local runtime provenance düzeltmesi

- Durum: **Kabul edildi teknik portability düzeltmesi; kullanıcı 2026-09-02'de yalnız
  repository hazırlığını onayladı, runtime yetkisiz**
- Karar: `ob-network-base-readiness-008` runner'ı zorunlu runtime-state ve pinned-source
  root girdileri alır. Girdiler absolute resolved path olarak manifest ve ayrı preflight
  provenance kanıtına yazılır. Cluster başlamadan D-094 predecessor revisionı, exact
  `p0-online-boutique` config sözleşmesi, stopped container `exit 130`/`OOMKilled=false`,
  exact volume ve source revision doğrulanır; mismatch artifact öncesi reddedilir.
- Gerekçe: D-094 state/source girdileri ignored ve checkout-localdır. Temiz canonical
  D-095 worktree bunları görmezken, gerçek D-094 checkout'u eski branch ve kullanıcıya ait
  tracked/untracked değişiklikler nedeniyle zorunlu clean-worktree kapısını geçmez.
- Alternatifler: Yeni worktree'de örtük yeni profile oluşturmak D-094 sürekliliğini;
  dirty checkout kapısını gevşetmek code provenance'ını; kullanıcı değişikliklerini stash/
  commit etmek scope sınırını bozduğu için reddedildi. Junction ile yolu gizlemek de gerçek
  fiziksel girdiyi manifestte görünmez bıraktığı için seçilmedi.
- Fayda: Temiz canonical kod ile D-094'ün gerçek stopped runtime state'i açık, bağımsız
  doğrulanabilir provenance üzerinden birleşir.
- Trade-off ve sınır: Makineye özgü absolute yollar portability girdisidir ve artifact'ta
  ifşa edilir. D-095 kimliği/süreleri/topolojisi/workload'u değişmez. Merge runtime,
  replacement normal veya fault yetkisi vermez; D-067 15u `2/3`, 10u `1/3` kalır.

## D-097 - Geçersiz D-095 runtime kanıtının kapanışı ve start capture kapısı

- Durum: **Repository-only kapanış/tooling; kullanıcı 2026-09-02'de onayladı; yeni
  runtime veya replacement yetkisiz**
- Karar: `ob-network-base-readiness-008`, canonical `089b675` üzerinde
  `minikube_start_failed / IF_SSH_AUTH` ile invalid/incomplete kapatılır ve ID yeniden
  kullanılamaz. İlk 5-file seal/receipt korunur; exact lastStart, bounded invalid assessment
  ve report 9-file final seal'e eklenir. Runner kapalı `008`i reddeder, yeni ön-kayıtlı ID
  yokken fail-closed durur ve gelecekte Minikube start stdout/stderr/exit code'unu artifact'a
  yazar.
- Gerekçe: D-096 provenance preflight geçti fakat existing-profile start, configured
  `id_rsa` public-key authentication kabul edilmediği için yaklaşık 23 dakika sonra kapandı.
  Base apply, workload ve observation başlamadı. İlk runner yalnız genel
  `minikube_start_failed` kaydetti; exact SSH mekanizması lastStart'ta kaldı.
- Alternatifler: Minikube'nun önerdiği profile delete'i uygulamak yetkisiz reset olduğu;
  `008`i tekrar kullanmak immutability'yi; console çıktısını kanıtsız özetlemek provenance'ı;
  dirty checkout veya kriterleri gevşetmek fail-closed sınırını bozduğu için reddedildi.
- Fayda: Geçersiz koşu ve exact yakın mekanizma yeniden oynatılabilir korunur; gelecekteki
  start failure kendi artifact'ında stdout/stderr/exit code taşır.
- Trade-off ve sınır: SSH auth failure yakın mekanizmadır, benzersiz kök neden değildir.
  Application readiness sonucu yoktur. D-067 15u `2/3`, 10u `1/3` kalır; yeni ID,
  tanı/reset, runtime, replacement normal ve fault ayrı karar/onay ister.

## D-098 - SSH-key provenance kapılı application-readiness replacement ön-kaydı

- Durum: **Kabul edildi preregistration; kullanıcı 2026-09-03'te SSH-auth araştırması ve
  diagnostic tasarımını onayladı, runtime yetkisiz**
- Karar: Yeni `ob-network-base-readiness-009`, kapalı `008` yerine D-095 koşullarını
  değişmeden tekrarlar. Cluster başlamadan explicit runtime-state public key'i ile stopped
  exact container `authorized_keys` key material'i eşleşmeli; host public key SHA-256
  `86bf057e...02b1`, fingerprint `SHA256:E8X6...BEOs` olmalıdır. Public provenance
  mühürlenir, private key içeriği yazılmaz. D-097 start stdout/stderr/exit capture korunur.
- Gerekçe: Salt-okunur araştırmada `008` için kullanılan `Documents\Makale` key fingerprint'i
  `XncU...5LQ`, container anahtarı `E8X6...BEOs` çıktı ve eşleşmedi. Container anahtarı,
  `44eb` runtime-state public key'iyle byte/fingerprint düzeyinde eşleşti. Bu, global Docker
  container adı ile yanlış checkout-local key kökünün bağlandığını doğrudan açıklar.
- Alternatifler: Profile delete/reset; authorized_keys veya private/public key değiştirmek;
  key kapısını atlamak; `008`i tekrar kullanmak; dirty checkout'ta çalışmak reddedildi.
  Bunlar sırasıyla yetki/kayıt kaybı, state mutasyonu, aynı hatanın tekrarı, immutability ve
  code provenance ihlali yaratır.
- Fayda: D-096 path provenance, fiziksel SSH credential congruence ile tamamlanır; yanlış
  worktree-state seçimi artifact ve cluster başlamadan reddedilir.
- Trade-off ve sınır: Key eşleşmesi SSH/start başarısını garanti etmez ve D-094 runtime
  kökünün benzersiz provenance'ını tek başına kanıtlamaz. D-095 süre/topoloji/workload/
  yorum sınırları değişmez. Merge runtime/replacement/fault yetkisi vermez; D-067 15u
  `2/3`, 10u `1/3` kalır.

## Açık kararlar

| ID | Soru | Karar için gerekli kanıt | Hedef aşama |
|---|---|---|---|
| O-001 | Online Boutique yerel ortamda sürdürülebilir biçimde çalışıyor mu? | Yazılım smoke testi ve temiz boot host stability tekrarı geçti; uzun pencere trace export kapısı bekleniyor | P1 öncesi |
| O-002 | Hangi servis CPU-stress pilotu için en uygun? | Çözüldü: `ob-cpu-normal-002` normal-baseline karşılaştırmasıyla `recommendationservice` seçildi; checkoutservice alternatif olarak korundu | Pilot P0 |
| O-003 | Failure manifestation için ana SLO nedir? | Çözüldü: `p1-cpu-001-slo-v1`; `/product/{id}` window-p95 `>345,992 ms` veya global frontend error rate `>0`, ilgili koşul art arda 3 dolu 5 sn pencere. Boş pencere zinciri keser. Üç normal run replay'inde yanlış manifestation 0 | Pilot P1 |
| O-004 | Kaç bağımsız run gerekli? | D-064 ile model-vs-rule baseline eşlenmiş event-level karşılaştırması için 60 bağımsız pozitif incident; false-alarm tahmini için ayrıca 60 normal kontrol donduruldu. Ladder taraması bu confirmatory sayıya katılmaz | Ladder geçiş bölgesi kanıtlandıktan sonra confirmatory collection |
| O-005 | Kullanılacak LLM ve sürüm hangisi? | Erişim, maliyet, tekrarlanabilirlik | LLM aşaması |
| O-006 | Mevcut host nasıl kararlı hale getirilecek veya hangi alternatif host kullanılacak? | Çözüldü: temiz boot, Ethernet kullanımı ve Wi-Fi’nin devre dışı bırakılması altında `P1-HOST-STABILITY-002` geçti | P1 öncesi |
| O-007 | Uzun deney pencerelerinde Jaeger trace verisi kayıpsız nasıl dışa aktarılacak? | Çözüldü: schema v3 ile 49/49 parça doğrulandı; maksimum parça 924/5000 trace | P1 öncesi |
| O-008 | CPU fiziksel-etki coverage kapısı gerçek 5 sn Prometheus scrape aralığıyla nasıl tanımlanmalı? | Çözüldü: D-018 ile her 300 sn fazda beklenen 60 gerçek aralığın en az 48'i (%80) zorunlu kılındı. `ob-cpu-low-002` invalid kaldı; değişiklik yalnız `cpu-recommendation-low-v2` ve yeni `ob-cpu-low-003` için geçerlidir | Sonraki low calibration öncesi |
| O-009 | Fault lifecycle UTC'si dış `kubectl exec` duvar saatinden mi, worker'ın gerçek başlama/tamamlanma olayından mı üretilmeli? | Çözüldü: D-021 ile worker-emitted canonical UTC fault sınırı; outer exec UTC tanısal kanıt; worker wall ve monotonic süreleri ayrı kapılar olarak seçildi | Yeni düşük CPU tekrarı öncesi |
| O-010 | D-030 hiçbir 15/20-user adayı seçmediğinde ikinci workload nasıl tasarlanmalı? | Çözüldü: D-033 ile 15 user, değişmeyen `200m` limit ve `50/100/150m` fault fiziği, yeni deneyler için prospektif `%5` (`10m`) nominal rezerv (`normal mean <=40m`) ve workload'a özgü profiller açıkça onaylandı | P3 ikinci workload öncesi |
| O-011 | P1 CPU'da geçerli fault manifestation `0/15` iken sonraki bilimsel tasarım ne olmalı? | Çözüldü: D-040 ile CPU stress RCA-only korunur; kademeli network delay için önce hedef/injector/SLO karar-desteği ve tooling kapısı tamamlanır | P2 network-delay tasarımı |
| O-012 | İlk network-delay hedefi, injector'u ve ölçüm sözleşmesi nedir? | Çözüldü: D-041 ile recommendationservice -> productcatalogservice, ayrıcalıksız Toxiproxy sidecar, normal-veriden dondurulmuş ilk-semptom/SLO ve bağımsız fiziksel-etki/cleanup kapıları seçildi | P2 canlı no-toxic overlay doğrulaması |
| O-013 | D-041 proxy overlay'i canlı sistemde fault olmadan kabul edilebilir overhead ve cleanup sağlıyor mu? | Çözüldü: D-042; 15-user no-toxic gate valid, median overhead +0,3415 ms <=5 ms, coverage 60/60, SLO manifestation yok, rollback/host/receipt geçti | Ayrı scientific network-delay ön-kaydı |
| O-014 | İlk network-delay scientific run hangi değişmez koşullarla yürütülmeli? | Çözüldü: D-043; `ob-netdelay-15u-001`, 15-user workload, 12-adımlı 0-750 ms ramp, frozen etki/semptom/SLO ve ayrı yürütme onayı | P2 ilk scientific network-delay run |
| O-015 | Invalid ilk network-delay attempt sonrası replacement nasıl güvenle hazırlanmalı? | Çözüldü: D-044; typed UTC canonicalization fixture'ı ve koşulları değişmeyen `ob-netdelay-15u-002` ayrı committe ön-kaydedildi | P2 replacement ön-kaydı |
| O-016 | Network-delay metadata normal final receipt'e nasıl tür-güvenli bağlanmalı? | Çözüldü: D-045; fault-class-aware dispatch, network verifier, canonical-JSON invalid receipt v2 fixture'ı ve değişmeyen `ob-netdelay-15u-003` ayrı committe ön-kaydedildi | P2 receipt tooling/replacement kapısı |
| O-017 | Proxy rollout sonrası tek canlı hedef pod kapısı termination yarışını gevşemeden nasıl beklemeli? | Çözüldü: D-046; 120/5 sn bounded tek-Ready-pod convergence, multiple/zero/not-ready negatif fixture'ları, finally host-after kaydı ve değişmeyen `ob-netdelay-15u-004` ayrı committe ön-kaydedildi | P2 live proxy stability/replacement kapısı |
| O-018 | Tek proxy pod 120 saniye boyunca neden Ready olmadı? | Çözüldü: `005` ve faultsuz server tanısı proxy'yi sürekli Ready/0 restart, server'ı CrashLoopBackOff gösterdi. Events 5 kez başarısız gRPC liveness probe sonrası kubelet restart'ını doğruladı; node pressure false ve OOMKilled yoktu | O-019 altında probe-timeout alt nedeni; replacement henüz belirlenmez |
| O-019 | Server 8080 gRPC liveness probe'u 1 saniyede neden yanıt vermedi? | Çözüldü: geçerli `002`de beş liveness kill ile CFS throttled-period 363/363 ve CPU pressure +21,271 sn eşzamanlı; OOM/memory/node pressure yok. CPU quota throttling/pressure güçlü yakın mekanizmadır, tek nihai neden iddiası değildir | Ayrı resource/probe replacement tasarım kararı; otomatik uygulanmaz |
| O-020 | 500m server CPU limiti no-toxic proxy podunu probe değişmeden kararlı kılıyor ve resource pressure'ı yeterince azaltıyor mu? | Çözüldü: valid `ob-network-resource-compat-005`; 23+34 stabil örnek, 13/13/180 sn, throttling %1,386, pressure +0,498 sn, provenance/host/rollback/19-file seal geçti | D-050 compatibility kapısı kapandı; scientific replacement ayrı açık karar/onay ister |
| O-021 | D-061 headroom hesabında yeni 500m normal baseline topology'si ve küçük örneklem belirsizlik yöntemi ne olmalı? | Çözüldü: D-067 no-toxic proxy overlay ve run-level maximum + `max(5ms, max-min range)` ölçüm payını, seed 20260821 altı-run sırasıyla sonuç görülmeden dondurdu | D-067 tooling ve altı yeni normal collection |

## Değişiklik kaydı

| Tarih | Karar | Değişiklik | Gerekçe |
|---|---|---|---|
| 2026-07-15 | D-001–D-010 | İlk sürüm oluşturuldu | Literatür değerlendirmesi ve kapsam daraltma kararı |
| 2026-07-27 | D-011 | Host stability ve telemetry merge bağımsız deney başlangıç kapıları olarak eklendi | P1-TELEMETRY-EXPORT-001 geçti; P1-HOST-STABILITY-001 WHEA Event 17 nedeniyle başarısız oldu |
| 2026-07-27 | D-011 | Telemetry merge kapısı kapatıldı; yalnız host stability kapısı açık kaldı | PR #10 iki commit ile merge edildi; `main` ve `origin/main` `f650bdd` revisionında senkron |
| 2026-07-28 | D-011 | Host stability kapısı kapatıldı; uzun pencere trace export kapısı eklendi | `P1-HOST-STABILITY-002` temiz boot altında WHEA ve Kernel-Power olayı olmadan geçti; `ob-host-stability-002` Jaeger 5.000 trace sınırında güvenli biçimde reddedildi |
| 2026-07-28 | D-011 | Uzun pencere trace export için schema v3 araç uygulaması tamamlandı; kapı canlı doğrulama bekliyor | Zaman parçalama, global trace ID tekilleştirme, boşluk ve limit negatif testleri geçti; bilimsel run başlatılmadı |
| 2026-07-28 | D-011 | Uzun pencere trace export canlı doğrulaması geçti; yalnız schema v3 merge kapısı açık kaldı | `ob-trace-chunk-live-001` 49/49 parçayı, 9.441 selected trace'i ve 100.056 spanı hatasız doğruladı |
| 2026-07-28 | D-011 | Schema v3 merge kapısı kapatıldı; P1 deney başlangıç kapılarının tamamı geçti | PR #12 iki commit ile merge edildi; `main` ve `origin/main` `c29e2b2` revisionında senkronlandı |
| 2026-08-02 | D-012 | Normal workload profili, çalışma zamanı seed uygulaması ve bilimsel metadata/receipt mühürleme kararı eklendi | Protokoldeki versioned workload, random seed, UTC lifecycle ve immutable kayıt şartlarını ilk bilimsel run öncesinde uygulanabilir ve bağımsız doğrulanabilir hale getirmek |
| 2026-08-02 | D-013 | Deployment sonrası ConfigMap, pod rollout, Prometheus runtime config ve run-scoped metric kapısı eklendi | `ob-cpu-normal-001` run'ında ConfigMap ile çalışan Prometheus config'i ayrıştı ve zorunlu metric modalitesi oluşmadı |
| 2026-08-02 | D-012 | Final receipt metadata doğrulamasında özgün 1–7 basamaklı UTC lifecycle değerlerinin korunması uygulandı | `ob-cpu-normal-002` ilk finalization denemesinde milisaniyeye kısaltılmış karşılaştırma değerleri metadata başlangıç/bitiş uyuşmazlığı üretti; immutable veri arşivleri değişmeden özgün UTC aktarımıyla doğrulama geçti |
| 2026-08-02 | D-014 | İlk CPU-stress kalibrasyon hedefi `recommendationservice` olarak seçildi | Normal-baseline filtreli CPU, memory, kullanıcı-yolu spanı, çağrı sıklığı, topoloji sadeliği ve log/kod yorumlanabilirliği checkoutservice ile karşılaştırıldı |
| 2026-08-02 | D-012 | Normal-baseline penceresi için tüm 15 deployment'ın pod UID ve restart sayısı başlangıç/bitiş kanıtına eklendi | Ölçüm sırasında sessiz pod değişimi veya restart oluşmadığını yalnız hedef servis için değil tüm deney sistemi için falsifiye edilebilir hale getirmek; süre, workload, fault veya SLO kararını değiştirmez |
| 2026-08-03 | D-015 | P1-CPU-001 manifestation kuralı fault verisi görülmeden `p1-cpu-001-slo-v1` olarak donduruldu | `/` DNS gecikmesi global latency nüfusunu baskılarken `/product/{id}` hedef recommendationservice ile semantik uyum ve 179/180 pencere kapsaması sağladı. Alternatifler global latency, `/`-hariç tüm rotalar ve sabit yüzde error eşiğiydi. Route kapsamı daha dar ve üç-run üst kuyruğu değişken; buna karşılık normal-p99 + üç ardışık pencere kuralı normal replay'de 0 yanlış manifestation verdi. Global error guard diğer kullanıcı hatalarını korur. Fault duyarlılığı henüz bilinmez; sonuç sonrası eşik gevşetilemez |
| 2026-08-03 | D-016 | İlk düşük CPU kalibrasyon profili `cpu-recommendation-low-v1` olarak fault verisi öncesi donduruldu | Kullanıcı onayıyla recommendationservice için yaklaşık 50m ek talep, 120 sn ramp ve 300 sn sabit evre seçildi. Deployment CPU limitini değiştirmek rollout; node-geneli stress tek-hedef ihlali yaratacağından mevcut konteynerde hash-pinned, zaman-sınırlı Python duty-cycle worker seçildi. Fiziksel kabul için iki 300 sn evrede en az 240 CPU intervali ve steady-baseline mean farkı en az 25m olmalı; throttling raporlanır. Talep yaklaşık olduğundan Prometheus kanıtı zorunlu, komut başarısı yetersizdir. Profil sonucu görülünce değiştirilemez |
| 2026-08-04 | D-017 | P1-CPU-001 SLO pencereleri `normal_baseline_start_utc` noktasına sabitlendi ve cooldown sonuna kadar faz sınırlarında yeniden hizalanmadan sürdürüldü | Kullanıcı açıkça onayladı. Alternatif injection başlangıcında yeniden hizalamaydı; bu seçenek fault zamanını feature üretimine sızdırıp manifestation/lead-time değerini birkaç saniye oynatabilirdi. Sabit grid pre/post karşılaştırılabilirliği ve falsifiye edilebilirliği artırır. Bedeli, injection başlangıcının pencere ortasına düşebilmesi ve ilk fault penceresinin karma içerikli olabilmesidir; gerçek injection UTC ayrıca korunur |
| 2026-08-04 | D-018 | CPU fiziksel-etki coverage kapısı `cpu-recommendation-low-v2` ile her 300 saniyelik baseline ve steady fazında en az 48 gerçek CPU-rate intervali olarak düzeltildi | `ob-cpu-low-002`, Prometheus kaynak serisinin tam 5 sn cadence ile faz başına yaklaşık 60 interval ürettiğini gösterdi; v1'deki 240 interval ulaşılamazdı. Kullanıcı %80 coverage olan 48/60 seçeneğini açıkça onayladı. Alternatif, scrape aralığını 1 sn'ye indirip yeni normal baselines toplamaktı; daha yüksek veri hacmi, ek altyapı değişkeni ve karşılaştırılabilirlik maliyeti nedeniyle seçilmedi. Hedef, +50m talep, +25m kabul büyüklüğü, workload, seed, SLO, 120 sn ramp, 300 sn steady ve cooldown değişmedi. Sınırlılık: %80 kapı kısa eksiklikleri tolere eder; gerçek interval sayısı ve cadence her run'da yine raporlanmalıdır. `ob-cpu-low-002` retroaktif kabul edilmez ve invalid kalır; ilk aday `ob-cpu-low-003` olur |
| 2026-08-04 | D-019 | Fault lifecycle UTC üretimi canonical trailing-`Z` biçimine bağlandı ve verifier geçersiz UTC'yi süre aritmetiğine sokmadan fail-closed raporlayacak | `ob-cpu-low-003` fiziksel etki ve telemetry kapılarını geçmesine rağmen injector `+00:00`, verifier ise `Z` üretti/bekledi; failure-list dönüş değeri `op_Subtraction` hatasına yol açtı ve final receipt oluşmadı. Alternatif olarak mevcut run'ı sonradan finalize etmek reddedildi; sonuç görüldükten sonra kapanış kapısını yeniden çalıştırmak immutable close-run zincirini zayıflatır. `ob-cpu-low-003` invalid kalır. Düzeltme yalnız UTC'nin eşdeğer gösterimini canonical hale getirir; fault, workload, SLO, coverage veya akademik kapsamı değiştirmez. Yeni aday `ob-cpu-low-004` olacaktır |
| 2026-08-04 | D-020 | İlk geçerli düşük CPU kalibrasyonunun tekrarlanabilirliği, koşulları değiştirilmemiş iki bağımsız tekrar (`ob-cpu-low-005`, `ob-cpu-low-006`) ile sınanacak | `ob-cpu-low-004` fiziksel CPU etkisini ve geçerli null manifestation sonucunu yalnız bir run'da gösterdi. Kullanıcı iki tekrarı açıkça onayladı. Alternatif olarak doğrudan severity artırmak reddedildi; tek-run sistem varyansı ile severity etkisini karıştırabilirdi. Her tekrar ayrı run ID, canonical revision, artifact, host ve receipt kapılarıyla yürütülür. Fayda, düşük profil etki/manifestation varyansını ölçmektir. Bedel, iki ek uzun lifecycle ve düşük şiddette yeniden null manifestation üretme olasılığıdır; bu sonuçlar yine geçerli bilimsel kanıttır |
| 2026-08-06 | D-021 | Fault lifecycle sınırları worker-emitted canonical UTC'ye bağlandı; dış exec UTC ayrıca korunur | `ob-cpu-low-006` gerçek worker süresi geçerken transport-inclusive faz süresi receipt kapısını reddetti. Tolerans gevşetilmedi; wall ve monotonic süreler yeni v3 profilde bağımsız doğrulanır |
| 2026-08-06 | D-022 | Worker source hash'i yeni v4 profilde UTF-8/LF canonicalization sonrası hesaplanır | `ob-cpu-low-007` LF/CRLF working-tree farkı nedeniyle fault öncesi reddedildi. Hash kaldırılmadı, v3 değiştirilmedi; platform bağımsız temsil yeni run ID için sürümlendi |
| 2026-08-06 | D-023 | Worker event Generic.List koleksiyonu resolver'a açık `.ToArray()` ile aktarılır | `ob-cpu-low-008` worker'ı 420 saniye tamamladı fakat PowerShell 5.1 `@($events)` binding kusuru lifecycle kanıtını reddetti; canlı koleksiyon şekli regression testine eklendi |
| 2026-08-06 | D-024 | İlk medium profil 100m ek talep ve en az 50m fiziksel etki kapısıyla donduruldu | Üç geçerli low run fiziksel etkiyi düşük varyansla tekrarladı fakat manifestation üretmedi; yalnız severity iki katına çıkarılarak diğer koşullar sabit tutuldu |
| 2026-08-06 | D-025 | Medium profil için koşulları değişmeyen iki bağımsız tekrar `ob-cpu-medium-002/003` olarak ön-kaydedildi | İlk geçerli medium run fiziksel etkiyi gösterdi fakat tek gözlem tekrarlanabilirlik veya high severity geçişi için yeterli değildir |
| 2026-08-06 | D-026 | CPU effect analyzer lifecycle'ı kapsayan tek cAdvisor counter serisini seçer ve belirsizlikte fail-closed durur | `ob-cpu-medium-002` eski kısa container serisinin aktif seriyi ezmesiyle 0/0 interval üretti; run invalid korundu ve eşikler değişmedi |
| 2026-08-06 | D-027 | Invalid `ob-cpu-medium-002` yerine değişmeyen medium-v1 koşullarıyla `ob-cpu-medium-004` ön-kaydedildi | `001/003` geçerli, `002` invalid olduğu için D-025 üç-geçerli-run seti yeni bağımsız run olmadan tamamlanamaz |
| 2026-08-07 | D-028 | İlk high profil 150m ek talep ve en az 75m fiziksel etki kapısıyla `ob-cpu-high-001` için donduruldu | Üç geçerli medium run düşük varyanslı yaklaşık 100m artış üretti fakat manifestation oluşturmadı; yalnız severity artırıldı ve 200m limit altında headroom korundu |
| 2026-08-07 | D-029 | High profil için koşulları değişmeyen iki bağımsız tekrar `ob-cpu-high-002/003` olarak ön-kaydedildi | İlk geçerli high run güçlü fiziksel etki fakat yalnız tek izole latency ihlali gösterdi; tek run tekrarlanabilirlik için yeterli değildir |
| 2026-08-10 | D-030 | 10/15/20-user fault'suz kapasite karşılaştırması, fail-closed seçim kapıları ve ikinci-workload run planı sonuç öncesi donduruldu | P3 en az iki workload ister; workload severity ile karışmadan ve host/CPU headroom kanıtı olmadan seçilemez |
| 2026-08-10 | D-031 | Kapasite runner'ına tam pod snapshot ve measurement-kapsayan tek CPU-serisi kapısı eklendi | İlk 20-user attempt'inde boolean pod sonucu açıklanamadı ve birden fazla cAdvisor serisi CPU özetini kontamine etti; invalid run retroaktif kabul edilmedi |
| 2026-08-10 | D-032 | 10-user `normal_baseline_seconds` ve aday `measurement_seconds` alanları 300 saniyelik tek kapasite sözleşmesine normalize edildi | İlk 10-user attempt'i measurement başlamadan yalnız alan adı uyumsuzluğuyla durdu; tarihsel profil değiştirilmedi |
| 2026-08-11 | D-033 | 15-user ikinci workload, `%5` nominal CPU rezervi, workload'a özgü eş-fizikli fault profilleri ve üç normal + altı randomize fault run ön-kaydedildi | D-030 eski kapılarla seçim üretmedi; kaynak-bütçesi analizi limit/fault fiziğini değiştirmeden 15-user seçiminin karşılaştırılabilirliği en iyi koruduğunu gösterdi ve kullanıcı açıkça onayladı |
| 2026-08-11 | D-034 | Fault orchestrator ve verifier'lar sürümlü workload profilini runtime/metadata boyunca parametreli ve fail-closed doğrulayacak şekilde genişletildi | 10-user hard-code'u 15-user provenance'ını engelliyordu; static YAML tek başına canlı loadgenerator bağını kanıtlamıyordu |
| 2026-08-11 | D-035 | Fault içermeyen 15-user scientific normal-baseline lifecycle'ı ayrı orchestrator, metadata ve receipt kapılarıyla kodlandı | Kapasite runner'ı dataset-dışıydı; bilimsel normal kontrolü yeniden etiketlemek yerine ayrı provenance ve fail-closed kapanış gerektiriyordu |
| 2026-08-15 | D-040 | CPU stress RCA-only olarak korundu; kademeli network delay için ayrı karar-desteği/tooling kapısı açıldı | P1 fiziksel actuation'ı tekrarladı fakat geçerli fault manifestation `0/15` ve pozitif lead-time `0` kaldı; kullanıcı O-011 yönünü açıkça onayladı |
| 2026-08-15 | D-041 | Network-delay hedef edge, Toxiproxy izolasyonu, fiziksel-etki, ilk-semptom ve manifestation sözleşmeleri fault verisi görülmeden donduruldu | Altı geçerli normal run'ın edge ve route replay'i ile privilege/cleanup/gerçek-imaj tooling kanıtı tasarım kapılarını geçti; scientific run yetkilendirilmedi |
| 2026-08-15 | D-042 | Canlı no-toxic Toxiproxy overlay compatibility kapısı geçerli tamamlandı | 15-user paired base/proxy ölçümünde +0,3415 ms median overhead, 60/60 coverage, null manifestation, stabil podlar, 0/0/0 host farkı, temiz rollback ve 90/90 offline receipt doğrulandı |
| 2026-08-15 | D-043 | İlk scientific network-delay run koşulları ve fail-closed tooling'i ön-kaydedildi | D-041/D-042 kanıtı üzerinde benzersiz run ID, deterministik ramp, frozen etki/SLO ve ayrı runtime onayı bağlandı; fault başlatılmadı |
| 2026-08-15 | D-048 | Host olay kapısı System RecordId sınırına taşındı ve `ob-network-probe-resource-002` değişmeden ön-kaydedildi | Circular log retention toplam sayımı non-monotonic yaptı; olay kimliği yeni host olayını doğrudan kanıtlar ve reset fail-closed kalır |
| 2026-08-15 | D-049 | O-019 geçerli no-fault diagnostic ile kapatıldı; replacement resource/probe tasarımı ayrıldı | Beş liveness kill, 363/363 throttled CFS period ve CPU pressure eşzamanlı; OOM/memory/node pressure yok; gözlemsel kanıt tek nihai neden veya otomatik ayar yetkisi vermez |
| 2026-08-20 | D-050 | Yalnız server CPU limitini 200m'den 500m'ye çıkaran no-fault compatibility adayı ve kapıları ön-kaydedildi | Probe/request/memory sabit tutularak quota hipotezi; Ready/restart ve en az yarı throttling/pressure azalmasıyla prospektif sınanır |
| 2026-08-21 | D-061–D-066 | Mentor dönütü headroom, delay ladder, 500m baseline reset, health-path ayrımı, 60-incident örneklem ve 2026-09-15 takvim kapısı olarak bağlandı | Pahalı deneme-yanılmayı azaltmak, sistem sürümü karışmasını önlemek, lead-time geçiş bölgesini ölçmek ve veri üretmeyen fault sınıfına açık durdurma sınırı koymak |
| 2026-08-21 | D-061 / O-021 | Headroom karar-destek girdileri makine-okunur donduruldu; eligible yeni 500m normaller `0/3 + 0/3` ve topology/uncertainty seçimi açık tutuldu | Uygun olmayan tarihsel veriden sahte sayı üretmemek ve akademik yöntemi analyzer koduna gizlememek |
| 2026-08-20 | D-051 | Kubectl JSON stdout/stderr kanalları ayrıldı ve değişmeyen `ob-network-resource-compat-002` ön-kaydedildi | `001` wrapper diagnostic satırını JSON'a karıştırdı; payload-only stdout ve ayrı stderr parser sınırını korur |
| 2026-08-21 | D-058 | Raw UTC verifier iki PowerShell runtime'ında eşdeğer hale getirildi ve ilk randomize fault slotu tamamlandı; kalan 750ms bloklar D-061–D-066 ile ileriye dönük durduruldu | Tek geçerli network-delay run'ı run-arası varyans veya sıra/gün etkisini ölçmezdi; mentor kapıları daha sonra ladder, yeni baseline ve prospektif örneklem tasarımını bağladı |
| 2026-08-21 | D-059 | D-058 ilk randomize fault slotu `ob-netdelay-15u-repeat-001` olarak koşullar değişmeden ön-kaydedildi | #81 sonrası aktif deployment, profile, toxic manager ve runner kimliği ilk immutable slota bağlandı; merge canlı fault yetkisi değildir |
| 2026-08-21 | D-060 | `control-001` için no-toxic matched-interval metadata ve geçerlilik sözleşmesi fault sonucundan eşik üretmeden donduruldu | Fault runner semantiği sahte injection/physical-effect beklentisi oluşturur; kontrol aynı maruziyet altında yalnız toxic yokluğu, null manifestation ve drift'i sınamalıdır |
| 2026-08-29 | D-081 | Preserved bootstrap state-consistency tanısı ve iki tooling kapanış kapısı ön-kaydedildi | D-079 existing-config restart dalını daralttı fakat state oluşum zinciri, subprocess exit code ve bağımsız CRI listesi açık kaldı |
| 2026-08-29 | D-082 | Invalid D-081 için inspect-shape kanıtı, kesin child-process/redirect kapanışı ve benzersiz `002` replacement'ı ön-kaydedildi | `001` snapshot öncesi property-shape hatasında durdu ve ilk seal açık redirect handle nedeniyle tamamlanamadı |
| 2026-08-29 | D-082 | `002` runtime invalid/incomplete kapandı; ID yeniden kullanılamaz | Zorunlu state capture'lar shell parse hatasıyla boş kaldı; semantic verifier capture exit/stdout semantiğini denetlemedi ve helper-alias çakışması gözlendi |
| 2026-08-31 | D-083 | Native argüman sınırı, state capture semantiği ve alias-safe verifier offline fixture'larla kapatıldı | D-082'nin iki bağımsız tooling kusuru yeniden runtime yapmadan falsifiable hale getirildi; yeni diagnostic ID veya runtime yetkisi verilmedi |
| 2026-08-31 | D-084 | Benzersiz `ob-k8s-bootstrap-state-consistency-003` aynı koşullar ve D-083 fail-closed kapılarıyla ön-kaydedildi | `001/002` immutable invalid kalır; state-consistency sorusunu değiştirmeden yeniden test etmek için yeni kimlik gerekir; runtime ayrı onaylıdır |
| 2026-08-31 | D-084 | `003` geçerli operational diagnostic olarak partial existing-state tutarsızlığını iki live boundary'de doğruladı | Minikube marker setini existing-config restart için yeterli saydı; essential kubelet/control-plane dosyaları yoktu. Bu yakın mekanizma dosya kaybının nedeni veya benzersiz kök neden değildir |
| 2026-08-31 | D-085 | `ob-k8s-bootstrap-recovery-001` exact-profile clean-bootstrap recovery tanısı olarak ön-kaydedildi | D-084 mekanizma kanıtından sonra recoverability'yi application/workload/fault olmadan sınamak; merge delete veya runtime yetkisi değildir |
| 2026-08-31 | D-085 | Clean-bootstrap recovery geçerli operational diagnostic olarak tamamlandı | Exact delete/yokluk, 31/31 stability, stopped/host/verifier/12-file replay geçti; recoverability desteklenir fakat state origin veya unique cause kanıtlanmaz |

## D-099 - Source-bound deploy kapısı ve dokuzuncu application-readiness kapanışı

- Durum: **Kabul edildi repository hazırlığı; runtime yetkisiz**
- Karar: `ob-network-base-readiness-009`, canonical `39f00a9` üzerinde SSH/start kapısını
  geçti fakat base overlay explicit `44eb` source root yerine code checkout'ındaki bulunmayan
  relative source yolunu çözmeye çalışarak `base_apply_failed` ile invalid/incomplete kapandı.
  Yeni `ob-network-base-readiness-010`, pinned upstream base ile canonical overlay'i geçici,
  source-bound deployment bundle içinde birleştirir ve bundle provenance'ını mühürler.
- Gerekçe: Source revision preflight'ı doğru kaynağı doğrulasa da deploy komutu farklı bir
  path tüketiyordu. Doğrulanan girdiyi gerçekten uygulanan girdiye bağlamak gerekir.
- Alternatifler: `009`i tekrar kullanmak; checkout içine junction/symlink eklemek; source
  kapısını atlamak; kriterleri değiştirmek reddedildi. Bunlar immutability, taşınabilirlik
  veya bilimsel sözleşme ihlali oluşturur.
- Fayda: Deploy girdisi artık exact pinned source'tan türetilir; relative checkout bağı
  artifact içindeki provenance ve semantic verifier ile yanlışlanabilir.
- Trade-off ve sınır: Geçici kopya ek disk/işlem maliyeti getirir ve readiness başarısını
  garanti etmez. D-098 süre/topoloji/workload sınırları değişmez; D-067 10u `1/3`, 15u
  `2/3` kalır. Merge runtime/replacement/fault yetkisi vermez.

## D-100 - Null-safe log capture ve onuncu application-readiness kapanışı

- Durum: **Kabul edildi repository hazırlığı; runtime yetkisiz**
- Karar: `ob-network-base-readiness-010`, canonical `8e15ef1` üzerinde source/apply ve
  observation aşamalarını geçti fakat boş log çıktısı `WriteAllLines`a null contents olarak
  ulaştığı için assessment öncesi invalid/incomplete kapandı. Yeni `011`, çıktı koleksiyonunu
  zorunlu `string[]` yapar ve no-output durumunu zero-byte kanıt olarak yazar.
- Gerekçe: Boş log geçerli bir gözlem olabilir; boşluk kanıtını exception veya uydurulmuş
  içerikle değiştirmeden byte düzeyinde korumak gerekir.
- Alternatifler: Boş log dosyasını atlamak; placeholder metin yazmak; `010`u valid saymak;
  aynı ID'yi tekrar kullanmak reddedildi. Bunlar kanıt eksikliği, veri uydurma, verifier
  bypass veya immutability ihlali yaratır.
- Fayda: Evidence capture sıfır satırda deterministik kalır ve assessment/verifier'a ulaşır;
  boş dosyanın hash'i bağımsız yeniden oynatılabilir.
- Trade-off ve sınır: Zero-byte dosya yalnız komutun çıktı üretmediğini kanıtlar, logun neden
  boş olduğunu açıklamaz. `011` preflight'ı exact post-`010` stopped container state'i
  `exit 137`/`OOMKilled=false` olarak bağlar; tolerans aralığı açılmaz. `010` gözlemleri
  olumsuz ama valid assessment değildir. D-067
  10u `1/3`, 15u `2/3` kalır; merge runtime/replacement/fault yetkisi vermez.

## D-101 - Geçerli application-readiness kapanışı

- Durum: **Tamamlandı; `ob-network-base-readiness-011` valid ve kapalı**
- Karar: Canonical `5bac21a` runtime'ında `011`, availability ve 34 stability örneğini tek
  UID, sabit restart `6`, Ready `34/34` ve sıfır bad state ile geçti. Semantic verifier,
  null-safe zero-byte previous log, host `0/0/0`, stopped exit 137/OOM false ve 16-file
  replay geçti. Runner allowlist'i boşaltılır.
- Gerekçe: D-095'ten beri eksik kalan mevcut-base application readiness sorusu, frozen
  operational ölçütlerle ve eksiksiz kapanış zinciriyle yanıtlandı.
- Alternatifler: Restart toplamı sıfır olmadığı için kanıtı reddetmek; yeni diagnostic'i
  otomatik açmak; sonucu D-067 normal sayımına eklemek reddedildi. Frozen ölçüt restart'ın
  stability içinde sabit kalmasını ister; bu diagnostic Dataset/headroom dışıdır.
- Fayda: Mevcut base + 10u koşulunda 180 saniyelik kararlılık bağımsız olarak doğrulanabilir.
- Trade-off ve sınır: Restart `6` stability öncesi tarihsel toplamdır; süreç yeniden oluşturma
  veya önceki normal koşunun benzersiz nedeni kanıtlanmaz. Wi-Fi/dış ağ sonucu çıkarılmaz;
  D-067 10u `1/3`, 15u `2/3` kalır. Normal/fault ayrı karar ve onay ister.

## D-102 - Wi-Fi host-network portability ve her-run bağlam kapısı

- Durum: **Kabul edildi; repository hazırlığı, canlı portability tanısı ve bilimsel runtime yetkisiz**
- Karar: Kullanıcının yurtta Ethernet bulunmayacağı ve Wi-Fi/telefon hotspot kullanacağı
  koşul için yeni Dataset-dışı `ob-host-network-portability-wifi-001` ön-kaydedilir. Exact
  fiziksel Wi-Fi adaptörü+sürücüsü, iki bağımsız 30 dakikalık aktif-yük penceresi ve bir
  10 dakikalık E2E kapanışta ayrı RecordId sınırlarıyla WHEA 17/Kernel-Power 41/BugCheck
  `0/0/0` üretmeli; uygulama/telemetry kapanışı geçmelidir. Sonraki D-067 normal run'ları
  başlangıç/sonunda aynı transport, adaptör ve sürücüyü kanıtlar. Wi-Fi run'ı yalnız bu
  geçerli qualification kanıtıyla açılır; adaptör/sürücü değişikliği yeniden yeterlilik ister.
- Gerekçe: P1 host-stability kanıtı Ethernet koşuluna aittir; D-101 Wi-Fi/dış ağ etkisini
  sınamamıştır. Buna karşılık scientific service/workload/telemetry yolu Minikube içinde
  yereldir. Bu nedenle erişim ağını scientific fault'tan ayırıp host donanım/sürücü
  kararlılığını prospektif kapı yapmak gerekir.
- Alternatifler: Wi-Fi'yi kanıtsız Ethernet ile eşdeğer saymak; yurt Wi-Fi ve her hotspotu
  ayrı scientific sistem sürümü yapmak; yalnız route tablosuna güvenmek reddedildi.
- Fayda: Aynı fiziksel adaptör+sürücü altında yurt Wi-Fi ve telefon hotspot taşınabilirliği,
  D-067 koşullarını değiştirmeden ve kişisel ağ kimliği kaydetmeden sınanabilir.
- Trade-off ve sınır: Sonuç evrensel internet erişimi, belirli access point/ISP kalitesi veya
  geçmiş arıza nedenselliği kanıtı değildir. SSID/BSSID/MAC/IP/gateway kaydedilmez. Ethernet
  kanıtı korunur; Dataset v1 ve D-067 `10u 1/3`, `15u 2/3` değişmez. Merge diagnostic,
  normal veya fault runtime yetkisi vermez.

## D-103 - D-102 Wi-Fi portability yürütme ve semantik doğrulama tooling'i

- Durum: **Repository hazırlığı; canlı runtime yetkisiz**
- Karar: `ob-host-network-portability-wifi-001` için tek-izinli runner ve bağımsız semantik
  verifier eklenir. Runner artifact oluşturmadan önce clean-boot host event `0/0/0`, C: boş
  alan `>=15 GiB`, Docker-ready, exact profile stopped, pinned source ve etkin exact Wi-Fi
  yolunu doğrular. İki 1800 sn aktif-yük penceresi arasında, sonra 600 sn E2E öncesinde
  loadgenerator yeniden oluşturulur; üç ayrı pod UID, RecordId host sınırı ve sabit
  adapter+sürücü zorunludur. E2E log/metric/trace/final receipt kapanışı geçmelidir.
- Gerekçe: D-102 kanıt tüketimini tanımladı fakat qualification kanıtını deterministik üreten
  yürütme/seal zinciri yoktu. Manuel süre veya özet, geçerli Wi-Fi kanıtı sayılamaz.
- Alternatifler: Tek 70 dakikalık kesintisiz pencere; elle Event Viewer/adapter notu; her
  pencere için ayrı diagnostic ID reddedildi. Seçilen üç-pencere zinciri aynı preregistration
  altında süreç UID'lerini ve kapanışları ayırır.
- Fayda: Başarı ve erken başarısızlık aynı runner, verifier ve immutable seal ile yeniden
  oynatılabilir; ağ konfigürasyonu değiştiren komut bulunmaz.
- Trade-off ve sınır: Üç pencere aynı boot dönemindedir; ayrı gün/host bağımsızlığı iddia
  edilmez. Runner yaklaşık 70 dakika artı deploy/kapanış sürer ve Wi-Fi bağlantısını kullanıcı
  önceden kurmalıdır. Merge live diagnostic, normal, fault veya D-067 sayım yetkisi vermez.

## D-104 - Windows sayısal NDIS physical-medium uyumluluğu

- Durum: **Repository-only teknik düzeltme; `001` artifact öncesi durdu, runtime yetkisiz**
- Karar: Windows'un bu hostta `NdisPhysicalMedium` değerini Wi-Fi için `9`, Ethernet için
  `14` sayısal enum olarak döndürmesi exact allowlist ile desteklenir; metinsel eşleşme de
  korunur. Bilinmeyen medium `unsupported` olarak fail-closed kalır.
- Gerekçe: Canonical D-103 preflight, bağlı Wi-Fi/tek etkin route koşulunda metinsel enum
  beklediği için `expected_active_physical_adapter_count:wifi:0` ile artifact öncesi durdu.
- Alternatifler: Adaptör adına `Wi-Fi` diye güvenmek veya physical-medium kontrolünü kaldırmak
  reddedildi; bunlar yerelleştirme/ad değişikliği ve sanal adaptör karışması riski taşır.
- Fayda: Gerçek Windows CIM/NetAdapter çıktısı desteklenirken fiziksel adaptör sınırı korunur.
- Trade-off ve sınır: Yalnız sınıflandırma uyumluluğudur; D-102 süre/eşik/yorum, diagnostic ID,
  Dataset v1 ve D-067 sayaçları değişmez. Merge canlı runtime yetkisi değildir.

## D-105 - PowerShell 5.1 throw-tokenization uyumluluğu

- Durum: **Repository-only teknik düzeltme; `001` artifact öncesi durdu, runtime yetkisiz**
- Karar: D-103 runner/verifier/test dosyalarındaki tüm bitişik `throw'...'` ve `throw"..."`
  biçimleri whitespace ayrımlı PowerShell ifadelerine çevrilir; contract testi bu tokenları
  runner ve verifier içinde kalıcı olarak yasaklar. Minikube stopped durumunda JSON ile birlikte
  gelen native exit `7` kaydedilir ve yalnız exact `Stopped/Stopped/Stopped` semantiğiyle kabul edilir.
- Gerekçe: Canonical D-104 preflight, Wi-Fi sınıflandırmasını geçtikten sonra bitişik throw
  tokenını PowerShell 5.1'de `throwexisting_profile_status_unreadable` komutu olarak yorumladı.
  Salt-okunur replay ayrıca geçerli stopped JSON'un Minikube tarafından exit `7` ile döndüğünü gösterdi.
- Alternatifler: Yalnız görülen satırı düzeltmek veya runtime'ı PowerShell 7'ye zorlamak
  reddedildi; aynı risk diğer failure branch'lerinde kalır veya mevcut Windows sözleşmesini değiştirir.
- Fayda: Bütün fail-closed dallar PS5.1 parser/runtime davranışıyla uyumlu olur.
- Trade-off ve sınır: Yalnız syntax uyumluluğudur; D-102/D-103 koşulları, `001`, Dataset ve
  D-067 değişmez. Merge runtime yetkisi değildir.

## D-106 - Ham-log Minikube durum yakalama uyumluluğu

- Durum: **Repository-only teknik düzeltme; `001` geçersiz/incomplete kapandı, yeni runtime yetkisiz**
- Karar: `archive-raw-logs.ps1`, Minikube durum çıktısını `[string[]]` olarak yakalar ve native
  exit code'u herhangi bir PowerShell pipeline işlemi yapılmadan hemen saklar. Metne dönüştürme
  ancak bundan sonra yapılır; exact `host: Running` ve exit `0` kapıları değişmez.
- Gerekçe: Onaylı `001`, iki `1800` saniyelik pencereyi ve `600` saniyelik E2E penceresini Wi-Fi
  kararlı/host `0/0/0` ile tamamladı; fakat kapanış, pipeline sonrası `$LASTEXITCODE` okuyarak
  çalışan profili yanlış biçimde stopped sınıflandırdı ve `archive_raw_logs` adımında fail-closed durdu.
- Alternatifler: Geçersiz kanıtı başarı saymak, ham log kapısını kaldırmak veya aynı kimliği tekrar
  kullanmak reddedildi.
- Fayda: PowerShell 5.1 native exit semantiği korunur ve ham log arşivleme kapısı yanlış negatif
  üretmeden çalışabilir.
- Trade-off ve sınır: Mevcut mühürlü kanıt geçersiz/incomplete ve immutable kalır. Bu düzeltme yeni
  diagnostic ID, preregistration veya runtime yetkisi vermez; Dataset v1 ve D-067 değişmez.

## D-107 - Wi-Fi portability replacement diagnostic `002`

- Durum: **Akademik karar kabul edildi; repository hazırlığı, canlı runtime ayrı yetkili**
- Karar: Tüketilmiş invalid/incomplete `001` tekrar edilmez. Yeni
  `ob-host-network-portability-wifi-002`, D-102'nin iki `1800` saniyelik aktif-yük ve bir `600`
  saniyelik E2E penceresi, üç farklı UID, sabit exact Wi-Fi adaptörü+sürücüsü, pencere başına
  host `0/0/0`, tam telemetry kapanışı ve offline receipt koşullarını aynen devralır.
- Gerekçe: `001` bilimsel/host koşullarında eşik ihlali göstermedi, ancak D-106 ile düzeltilen
  kapanış-tooling kusuru nedeniyle geçerli qualification üretemedi. Prospektif yeni kimlik,
  immutable başarısız kanıt ile yeni yürütmeyi ayırır.
- Alternatifler: `001`i yeniden kullanmak, kapanış kapısını kaldırmak veya kısmi pencereleri başarı
  saymak reddedildi.
- Fayda: Tek teknik delta altında falsifiable replacement qualification sağlar.
- Trade-off ve sınır: D-106 status yakalama dışında kriter değişmez. Merge runtime değildir;
  Dataset v1, D-067 ve fault/normal yetkileri değişmez.

## D-108 - Explicit Minikube state-root propagation

- Durum: **Repository-only teknik düzeltme; `002` invalid/incomplete kapandı, yeni runtime yetkisiz**
- Karar: Ortak `env.ps1`, çağıran süreçte explicit olarak tanımlanmış `MINIKUBE_HOME` değerini
  korur; yalnız değer boşsa repository-local varsayılanı atar.
- Gerekçe: `002`, `1800/1800/600` pencerelerini Wi-Fi kararlı ve pencere başına host `0/0/0`
  ile tamamladı. Alt `archive-raw-logs.ps1`, `env.ps1` nedeniyle onaylı harici state root yerine
  repository-local boş/stopped profile'a baktı ve E2E kapanışını yanlış negatif kapattı.
- Alternatifler: Ham-log kapısını kaldırmak, `002`yi başarı saymak veya aynı kimliği tekrar etmek
  reddedildi.
- Fayda: Runner tarafından doğrulanmış exact runtime state root, kapanış alt süreçlerine taşınır.
- Trade-off ve sınır: Explicit ortam değerinin doğruluğu çağırana aittir; runner bunu önceden exact
  resolve eder. `002` immutable invalid/incomplete kalır; yeni kimlik/runtime, Dataset veya D-067
  yetkisi oluşmaz.

## D-109 - Wi-Fi PCIe host-remediation stop gate

- Durum: **Akademik karar kabul edildi; mevcut host yolunda uzun Wi-Fi runtime bloke**
- Karar: Aynı MediaTek MT7921 -> Intel PCIe Root Port #14 yolunda iki kapanış sonrası oluşan
  WHEA-17 kümeleri nedeniyle yeni portability/scientific Wi-Fi runtime, ASUS destek veya yetkili
  servis tarafından doğrulanmış remediation ve yeni prospektif clean-boot qualification olmadan
  çalıştırılmaz.
- Gerekçe: `001` sonrası 307 ve `002` sonrası 12 corrected PCIe olayı tekrar edilebilir bir host
  risk sinyalidir. Resmî ASUS karşılaştırmasında kurulu WLAN `3.0.1.1314` ve chipset `10.1.31.2`
  yayımlanan sürümlerle eşleşir; sistem BIOS `311`, görünen destek paketi `310`dan yenidir.
- Alternatifler: WHEA kapısını gevşetmek, event logging'i kapatmak, üçüncü taraf sürücü kurmak,
  BIOS downgrade veya yeni 70 dakikalık deneme reddedildi.
- Fayda: Teknik kapanış sorununu gerçek host kararlılığı sinyalinden ayırır ve güvenilmez Wi-Fi
  kanıtının D-067'ye sızmasını engeller.
- Trade-off ve sınır: Bu karar donanım arızası teşhisi değildir; corrected PCIe sinyaline dayalı
  fail-closed araştırma kapısıdır. Ethernet tarihsel kanıtı, Dataset v1 ve D-067 sayaçları değişmez.

## D-110 - Ethernet 10u normal replacement ön-kaydı

- Durum: **2026-09-08 kullanıcı onayıyla repository hazırlığı; merge ve canlı runtime yetkisiz**.
- Karar: `ob-netdelay-500m-normal-10u-005`, invalid `10u-004` sonrasında özgün D-067
  `10u-002` yuvasını aynı 10/1/1, no-toxic, 500m/100m/100m, 120/5, 300/300 ve 60/48
  koşullarıyla telafi etmek için ön-kaydedilir. `10u-003` final slot kalır.
- Gerekçe: D-101 application-readiness kanıtı ve Ethernet tarihsel bağlamı devamı değerlendirmeyi
  destekler; D-109 Wi-Fi yasağını kaldırmaz. Mevcut boot `12/0/0`, Wi-Fi disconnected
  olduğundan live başlangıç uygun değildir. Yeni koşu Ethernet-only, wireless Disabled/absent,
  temiz boot `0/0/0`, >=15 GiB, exact stopped profile ve pinned local source kapılarına bağlıdır.
- Alternatifler: Tüketilmiş `004`ü yeniden kullanmak, final `003` slotunu öne almak, Wi-Fi
  üzerinden devam etmek veya yalnız bağlantı varlığını host yeterliliği saymak reddedildi.
- Fayda: Değişmeyen bilimsel tasarımda replacement kimliğini ve kaynak/state-root zincirini
  runtime öncesi açıkça bağlar; event-query hataları sıfır sayılmaz.
- Trade-off ve sınır: Yeni kapılar hazırlık yükü getirir; Ethernet evrensel host güvenliği
  kanıtı değildir. Exact state-root ve merged revision sonraki ayrı runtime onayında belirtilir.
  Reboot/adaptör değişikliği otomatik yapılmaz. Başarı ancak 10u sayısını 1/3'ten 2/3'e taşır;
  mevcut sayımlar, Dataset, SLO, ladder, örneklem ve 2026-09-15 stop gate değişmez.
- Kanıt/ön-kayıt: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-005-preregistration.md`.

### D-110 yürütme sonucu (2026-09-08; tasarım değişikliği değildir)

Ayrı açık onaylı `10u-005`, canonical `c67b37a` üzerinde preflight/base/run-ID/workload
kapılarından sonra `target_pod_count_invalid:2` nedeniyle invalid/incomplete kapandı.
Warm-up/baseline başlamadı. Rollback, stopped profil, exit137/OOM false, host `0/0/0`
ve sabit Ethernet kapanışı doğrulandı. Başarısız PodList saklanmadığından terminating
predecessor açıklaması hipotezdir. ID tüketildi; Dataset/D-067 değişmez. Yeni kimlik,
stabilite kriteri veya runtime seçilmedi. Ayrıntı ID'nin `-report.md` dosyasındadır.

## D-111 - Normal runner yakınsama ve başarısızlık kanıtı

- Durum: **2026-09-09 kullanıcı onaylı repository hazırlığı; yeni run/diagnostic kimliği ve runtime yetkisiz**.
- Karar: D-046'nın proxy rollout sonrası tüm selector kümesinde tek Ready pod ve Ready
  `server`/`network-delay-proxy` koşulu normal runner'a en çok 120 sn / 5 sn ile taşınır.
  Sonrasında mevcut D-038 120 sn / 5 sn sabit kimlik/restart stabilitesi aynen uygulanır.
  Terminating pod'lar filtrelenmez; zorla pod silinmez; deadline sonrasında Ready başarı sayılmaz.
- Gerekçe: `10u-005` rollout başarısından sonra 2 pod nedeniyle doğru biçimde durdu.
  Deployment rollout başarısı selector PodList'in tek öğeye indiği anlamına gelmez.
  Başarısız ham PodList kaydedilmediğinden bu koşunun exact nedeni kanıtlanamaz.
- Alternatifler: Tek-pod kapısını gevşetmek, terminating pod'ları gizlemek, sabit kör sleep,
  zorla silmek veya `005`i tekrar kullanmak reddedildi. Ayrı bounded yakınsama mevcut
  stabilite penceresinin yerine geçmez ve pencereyi kısaltmaz.
- Fayda: Yakınsama gözlemleri ham PodList ile korunur. Stabilite başarısızlığı ayrı
  `.failure.json` üretir; query hatasında PodList null ve hata açık kalır. Rollback/stop
  sonrasında host, ağ, profile ve container kanıtı bağımsız denenir; kısmi hata başarı sayılmaz.
  Ortak RecordId helper'ı yalnız NoMatchingEventsFound durumunu sıfır kabul eder;
  erişim/diğer sorgu hataları fail-closed olarak çağırana aktarılır.
- Trade-off/sınır: Yakınsama ek en çok 120 sn gözlem bütçesi getirir; son API isteği 5 sn
  request-timeout ile sınırlıdır, deadline sonrası sonuç kabul edilmez. Hata capture'ı ek
  yer kullanır; kanıt yazma/okuma hataları gizlenmez. Hiçbir test `005` kök nedenini kanıtlamaz.
- Kapanış: `005` invalid/incomplete ve kapalıdır; 8 dosyalık seal/replay korunur. Yeni ID
  seçilmedi. D-067 10u 1/3, 15u 2/3, Dataset, D-109, SLO, 300/300, 60/48, ladder,
  örneklem ve 2026-09-15 stop gate değişmez. Merge yeni runtime yetkisi vermez.
- Doğrulama: `test-normal-convergence-closure.ps1` PowerShell 5.1/7 fixture'ları; mevcut
  stabilite, normal runner ve decision-input testleri; `005` 8/8 SHA replay.

Repository doğrulaması: PowerShell 5.1/7 D-111 fixture'ları (7 yakınsama, 1 başarısız
stabilite, 7 kapanış, consumed-ID rejection) geçti. Ortak host okuyucusunun no-match ve
access-error testleri iki sürümde geçti. Mevcut stabilite/normal runner ve decision-input
testleri geçti; `005` stopped/rollback/host/network kapanışı offline doğrulandı ve 8/8
hash replay geçti. Bu doğrulamalar canlı recovery, normal başarı veya kök neden kanıtı değildir.
## D-112 - Mentörün 2026-09-09 hazırlık, dokuz koşu ve staj kapsamı kapıları

- Durum: **Kabul edildi; ileriye dönük yönetişim, canlı runtime yetkisiz**.
- Karar: D-065'in `2026-09-15` tek tarih kapısı ve ilk aşamadaki `5 x 2 x 3` tarama
  yükümlülüğü ileriye dönük değiştirilir. `2026-09-19` hazırlık kapısı altı geçerli yeni
  500m normal, mühürlü headroom ve health-path ayrım kanıtı ister; yetişmezse fault hazırlığı
  durur ve alternatif ortam mentöre götürülür. Hazırlık geçerse headroom kaydı sonuçlardan önce
  üç delay ve tek workload seçer. Dokuz geçerli run sonunda hiçbir hücre `2/3` manifestation
  ve en az 15 saniye lead-time üretmezse network delay negatif sonuçla kapanır.
- Yürütme/kapsam: D-109 nedeniyle Wi-Fi tekrarlanmaz; Ethernet aktiftir. Tek-run runner
  gözetimsiz kuyruk değildir; kuyruk ancak ilk hatada duran, no-retry ve benzersiz-ID kapılı
  ayrı tooling kararıyla eklenir. Her run ortam notu taşır. Staj çıktısı altı normal, headroom,
  probe ayrımı, dokuz-run tarama, bulgu/negatif sonuç ve teknik rapordur; feature/model/LLM/RCA
  yeni kapsam kararı olmadan gelecek çalışmadır.
- Gerekçe: Eski tarih network delay'i sınamadan eleyebilirdi; 30 koşu yürütme maliyeti yüksekti.
  Koşu-sayısı kapısı bilimsel denemeyi tamamlarken sınırsız negatif denemeyi engeller.
- Alternatifler: Eski tarihi korumak, tarihi koşulsuz uzatmak, 30 koşuyu zorlamak, Wi-Fi'yi
  yeniden denemek ve veri olmadan modellemeye geçmek reddedildi.
- Fayda: Hazırlık gecikmesi fault yetersizliğinden ayrılır; ortam notları varyasyonu görünür kılar.
- Sınırlılık: Tek workload/üç delay dış geçerliliği daraltır; seçim önceden mühürlenir. Dokuz
  run confirmatory 60 pozitif/60 normal hedefinin yerine geçmez. Karar runtime yetkisi vermez.
- Kaynak: `Umut_Zaif_Rapor_Geri_Bildirimi_2026-09-09_kisa.pdf`, Emre Aşkın, 9 Eylül 2026.

## D-113 - D-112 altında Ethernet 10u-006 replacement ön-kaydı

- Durum: **2026-09-09 kullanıcı onaylı repository hazırlığı; merge ve canlı runtime yetkisiz**.
- Karar: Yeni `ob-netdelay-500m-normal-10u-006`, invalid `005` sonrasında özgün D-067
  `10u-002` slotunu telafi etmek için ön-kayıtlıdır. `10u-003` final slot kalır. D-110
  Ethernet/clean-boot/source/state-root ve D-111 yakınsama/kapanış kapıları devralınır;
  10/1/1, no-toxic, 500m/100m/100m, 120/5 stabilite, 300/300 ve 60/48 değişmez.
- Gerekçe: `005` bilimsel pencereden önce kapandı. D-111 teknik düzeltmesi yeni kimlik
  gereğini kaldırmaz; D-112 politika kontrolü, manuel başlatma ve ortam notu artık zorunludur.
- Alternatifler: `005`i tekrar kullanmak, `003`ü öne almak, gözetimsiz kuyruk kurmak veya
  eski 15 Eylül/30-run planını sürdürmek reddedildi. Tek run manuel başlatılır, auto-retry yoktur.
- Fayda: Yeni kimlik eski kanıtı korur; mandatory BackgroundLoadNote ve otomatik zaman,
  node/pod/network/hata notları ortam değişkenlerini görünür kılar. Bunlar dışlama kuralı değildir.
- Trade-off/sınır: Operatör manuel başlatma ve arka plan yükü beyanından sorumludur;
  bilinmeyen yük açıkça belirtilir. Ortam notu finally sonrası mühürlenir. Başarı yalnız
  10u 1/3 -> 2/3 sağlar; mevcut sayaçlar, Dataset ve fault yetkisi değişmez.
- D-112 bağı: 19 Eylül hazırlık kapısı, altı normal + headroom + probe ayrımı ve önceden
  seçilecek 3 delay/1 workload/9 geçerli run taraması geçerlidir. Yeni hücre veya akademik
  sonuç seçilmedi; model/LLM/RCA gelecekte kalır. D-109 Wi-Fi yasağı sürer.
- Kanıt: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-006-preregistration.md`.

### D-113 yürütme sonucu (9 Eylül; 10 Eylül 2026 yerel kapanış)

`006`, canonical `7627817` üzerinde ayrı runtime onayıyla yakınsama, 25 gözlemli
stabilite ve 300.0112031 sn baseline sonrasında `archive_telemetry` hatasıyla kapandı.
Docker Engine erişimi kapanışta kayıptı; rollback failed, stop exit 82, özgün host 0/0/0
ve Ethernet sabit. Telemetry, scientific metadata ve final receipt yok; ID invalid/incomplete
ve tüketilmiş. Ham/işlenmiş log hashleri 17/17 + 17/17 geçti. 10 Eylül salt-okunur ek
kontrolünde exact profil stopped, container exited/137/OOM false doğrulandı; bu sonradan
doğrulama özgün rollback/stop hatasını onarmaz. D-067/Dataset değişmedi; yeni kimlik,
 recovery veya runtime seçilmedi. Ayrıntı `006-report.md` dosyasındadır.

## D-114 - Invalid 006 kapanışı ve manuel Ethernet 007 ön-kaydı

- Durum: 2026-09-10 kullanıcı onaylı repository hazırlığı ve PR; merge/runtime ayrı onaylıdır.
- Karar: `ob-netdelay-500m-normal-10u-006` kalıcı kapalıdır; runner artifact bulunmasa da
  reddeder. Yeni `ob-netdelay-500m-normal-10u-007` özgün 10u-002 slotunu devralır;
  10u-003 final kalır. D-110/D-111/D-112/D-113 koşulları aynen korunur.
- Gerekçe: 006 telemetry ve tam kapanış olmadan bilimsel geçerlilik sağlayamaz.
  Kullanıcı Engine kaybı incelemesini reddetti; neden bilinmiyor olarak korunur.
- Alternatifler: 006'yı yeniden kullanmak, eksik kanıtı geçerli saymak veya final slotu
  öne almak reddedildi. İnceleme yerine mevcut kapılarla yeni manuel deneme seçildi.
- Fayda: Her denemenin provenance ve başarısızlık kanıtı ayrı korunur; auto-retry yoktur.
- Trade-off/sınır: Engine kaybının nedeni çözülmediği için tekrar başarısızlık mümkündür.
  Bu karar recovery kanıtı değildir; gelecek preflight ve base availability zorunludur.
  Reset/delete yetkisi yoktur. D-067 10u 1/3, 15u 2/3; Dataset ve eşikler değişmez.
- Kanıt: `ob-netdelay-500m-normal-10u-006-report.md`, değişmeyen 20-dosyalık seal ve
  `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-007-preregistration.md`.

## D-115 - Tüketilmemiş 007 için USB tethering / telefon Wi-Fi koşulu

- Durum: 2026-09-10 kullanıcı onaylı prospektif hazırlık/PR; merge ve yeni runtime ayrı kapıdır.
- Karar: 007 için D-114 Ethernet-only koşulu, bilgisayar -> USB -> telefon -> Wi-Fi
  olarak değiştirilir; `usb_tether_wifi` ayrı transport değeridir. Önceki Ethernet
  preflight aktif adaptör bulamadı, artifacts/start oluşmadı; 007 tüketilmedi.
- Gerekçe: Kullanıcı mevcut telefon Wi-Fi paylaşımını, ileride KYK ortamında kullanma
  amacıyla sınamak istiyor. Adaptör Remote NDIS, USB bus, medium 0, driver 10.0.26100.1
  olarak salt okunur gözlendi. USB, Ethernet etiketiyle kaydedilmez.
- Alternatifler: Fiziksel Ethernet beklemek veya mobil veri kullanmak. Kullanıcı önce
  telefon Wi-Fi yolunu seçti; mobil veri ayrı gelecek ön-kayıt, otomatik fallback yoktur.
- Fayda: Host MediaTek Wi-Fi yolu kullanılmadan yeni bağlantı koşulu izlenebilir olur.
  006 kanıtı değişmez; host WHEA/Kernel-Power/BugCheck sıfır kapıları korunur.
- Trade-off/sınır: Telefon upstream'i hosttan doğrulanamaz. Operatör telefon mobil verisini
  kapatıp Wi-Fi-only beyan eder; gözlenen değişiklik/kopma raporlanır ve koşul ihlali valid
  kabul edilmez. Tek başarı Ethernet eşdeğerliği veya gelecekteki KYK kararlılığı değildir.
- Bilimsel kapsam: Workload, kaynak, topology, pencere ve geçerlilik eşikleri aynı kalır.
  Transport farklılığı covariate olarak raporlanır; eski koşular yeniden etiketlenmez.
  Normal geçerliliği tüm kapılara bağlıdır; koşullar arası eşdeğerlik iddiası kurulmaz.
  D-067 sayaçları şimdilik 10u 1/3, 15u 2/3. Headroom analizi transport farkını açıkça
  taşımalı; maddi performans etkisi saptanırsa eski normallerle doğrudan kıyas durdurulur.
- D-112 19 Eylül, altı normal/headroom/probe ve dokuz-run kapıları; D-109 host Wi-Fi
  yasağı korunur. Engine kaybı incelemesi yapılmaz; recovery, reset veya fault yetkisi yoktur.

### D-115 execution closure (recorded 2026-09-30)

007 ran on 2026-09-12 at canonical 6c6a7ac. It completed the baseline and rollback,
but post-stop network capture found no IPv4 default route. Original closure records
Stopped profile, exited/137/OOM false container and host 0/0/0; network closure failed.
Scientific metadata and final receipt are absent. The ID is consumed and permanently
closed invalid/incomplete. Partial upper-tail 1013.642 ms and 60/60 windows cannot
enter accepted headroom or Dataset counts; D-067 remains 10u 1/3 and 15u 2/3.
The 20-file closure seal preserves original evidence. See 007-report.md for limits.

As of 2026-09-30, these records do not establish the D-112 preparation requirements
by 2026-09-19. Fault preparation must stop; an alternative environment requires a
mentor decision. This closure does not extend the deadline or authorize a new run.

## D-116 - Evidence-based preparation without a calendar deadline

- Status: user-approved prospective schedule decision, 2026-09-30. This records the
  user's extension of the project schedule; it does not claim a new mentor approval.
- Decision: remove the D-112 2026-09-19 calendar stop prospectively, with no replacement
  date. Preparation proceeds by completed work and sufficient valid data. Earlier
  deadline statements and the 007 closure remain historical records of their time;
  D-116 controls future work and removes the date-triggered alternative-environment
  referral. No scientific design, host-safety or evidence gate is waived.
- Required before fault execution: six valid new 500m normal baselines, sealed
  quantitative headroom analysis, and versioned health-path isolation proof.
  Missing evidence blocks fault execution, not separately authorized preparation.
- Sufficient data retains its preregistered meaning: 3 valid 10u and 3 valid 15u
  normals; then exactly 3 delay levels x 1 workload x 3 valid repeats = 9 valid
  screening runs. Continue only if at least one selected cell has frozen manifestation
  and >=15 seconds lead time in 2/3 valid repeats; otherwise report the negative result.
  The future confirmatory 60-positive/60-control target is unchanged. Within-run
  windows do not increase the independent sample count.
- Reason: the user prioritizes producing reproducible, sufficient data over a calendar
  deadline. An elapsed date alone does not establish scientific failure.
- Alternatives: keep the old date, set another arbitrary deadline, or relax data
  requirements. Only removal of the calendar stop is selected; none of the alternatives
  changes the scientific requirements.
- Benefit: scheduling is separated from readiness and the scientific stop decision.
- Trade-off/limitation: completion time is open-ended and infrastructure costs may
  increase. This does not permit extending the nine-valid-run screen until a positive
  result appears. Invalid attempts remain preserved and cannot count or reuse IDs.
- Scope: existing internship deliverables and future model/LLM/graph boundary remain.
  D-109 host Wi-Fi block, D-115 transport scope, manual/no-retry collection, per-run
  environment notes, frozen thresholds and separate runtime approvals remain binding.
  No replacement identity, automatic queue, fault or live run is authorized here.
- Current evidence: 007 remains invalid/incomplete; D-067 stays 10u 1/3 and 15u 2/3.
  Its closure report and 20-file seal are delivered with this decision for provenance.
- Verification: policy checks require the active evidence gate and reject restoring
  a calendar stop in active guidance. Fixture mutations test missing prerequisites
  and missing scientific stop rules. Historical files and sealed evidence are not rewritten.

Repository verification: the policy passes with evidence-based preparation and
runtime_authorized=false. PowerShell 5.1/7 fixtures pass one positive and nine negative
cases (prerequisites, scientific stop, authorization, restored deadline, missing source).
007 is explicitly rejected by the runner; its sequence slot is null pending a new
preregistration. No replacement ID is invented. Closed-ID and sequence tests preserve
the final 003 slot. The closure seal remains 20/20.

## D-116 - Evidence-based preparation without a calendar deadline

- Status: user-approved prospective schedule decision, 2026-09-30. This records the
  user's extension of the project schedule; it does not claim a new mentor approval.
- Decision: remove the D-112 2026-09-19 calendar stop prospectively, with no replacement
  date. Preparation proceeds by completed work and sufficient valid data. Earlier
  deadline statements and the 007 closure remain historical records of their time;
  D-116 controls future work and removes the date-triggered alternative-environment
  referral. No scientific design, host-safety or evidence gate is waived.
- Required before fault execution: six valid new 500m normal baselines, sealed
  quantitative headroom analysis, and versioned health-path isolation proof.
  Missing evidence blocks fault execution, not separately authorized preparation.
- Sufficient data retains its preregistered meaning: 3 valid 10u and 3 valid 15u
  normals; then exactly 3 delay levels x 1 workload x 3 valid repeats = 9 valid
  screening runs. Continue only if at least one selected cell has frozen manifestation
  and >=15 seconds lead time in 2/3 valid repeats; otherwise report the negative result.
  The future confirmatory 60-positive/60-control target is unchanged. Within-run
  windows do not increase the independent sample count.
- Reason: the user prioritizes producing reproducible, sufficient data over a calendar
  deadline. An elapsed date alone does not establish scientific failure.
- Alternatives: keep the old date, set another arbitrary deadline, or relax data
  requirements. Only removal of the calendar stop is selected; none of the alternatives
  changes the scientific requirements.
- Benefit: scheduling is separated from readiness and the scientific stop decision.
- Trade-off/limitation: completion time is open-ended and infrastructure costs may
  increase. This does not permit extending the nine-valid-run screen until a positive
  result appears. Invalid attempts remain preserved and cannot count or reuse IDs.
- Scope: existing internship deliverables and future model/LLM/graph boundary remain.
  D-109 host Wi-Fi block, D-115 transport scope, manual/no-retry collection, per-run
  environment notes, frozen thresholds and separate runtime approvals remain binding.
  No replacement identity, automatic queue, fault or live run is authorized here.
- Current evidence: 007 remains invalid/incomplete; D-067 stays 10u 1/3 and 15u 2/3.
  Its closure report and 20-file seal are delivered with this decision for provenance.
- Verification: policy checks require the active evidence gate and reject restoring
  a calendar stop in active guidance. Fixture mutations test missing prerequisites
  and missing scientific stop rules. Historical files and sealed evidence are not rewritten.

## D-117 - Manual USB phone-Wi-Fi replacement 008

- Status: user-selected repository preparation on 2026-09-30; merge/runtime separate.
- Decision: preregister ob-netdelay-500m-normal-10u-008 at the original 10u-002 slot;
  10u-003 stays final. Inherit D-115 USB/phone-Wi-Fi conditions and D-116 evidence gate.
- Reason: 007 completed baseline but failed post-stop default-route capture; its ID
  and evidence remain closed. The user explicitly selected the same transport again.
- Alternatives: mobile data, physical Ethernet, or defer a replacement. Same-transport
  independent collection was selected; no automatic fallback, queue or retry.
- Benefit: preserve per-attempt provenance while continuing authorized preparation.
- Trade-off/limits: route-loss cause is unknown and no remediation is claimed; recurrence
  is possible. All pre/post route and scientific gates remain frozen. No Engine-loss
  investigation, reset or device reconfiguration. A failed started attempt consumes 008.
- Counts: 10u 1/3, 15u 2/3 unchanged; valid 008 would advance only 10u to 2/3.
- Evidence: p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-008-preregistration.md.
  Separate runtime approval must name merged revision/state-root and fresh operator notes.

### D-117 execution closure (2026-10-01)

At the user request, 008 is closed invalid/incomplete and must not be reused.
Baseline and archive checks completed but rollback failed (TLS handshake timeout)
and stop returned 82. Historical closure records Stopped, exited/255/OOM false,
host 0/0/0 and USB context; these do not repair failed cleanup. Partial 118.893 ms
is excluded from accepted headroom. D-067 remains 3/6. Original 19-file seal is
preserved; see 008-report.md. No replacement, runtime or Engine-loss investigation
authorized.

Repository closure permanently rejects 008 before runtime even if local artifact
directories are absent. The decision-input sequence lists 008 as invalid, restores
the replacement slot to null/pending preregistration, and preserves 10u-003 as the
final slot. Metadata support remains only for historical replay. No replacement ID
or execution authority is created.

## D-118 - Manual USB phone-Wi-Fi replacement 009 with host adapter isolation

- Status: **User-approved repository preparation on 2026-10-01; local commit only,
  push/PR deferred for joint delivery; live runtime separately authorized.**
- Decision: preregister `ob-netdelay-500m-normal-10u-009` at the original 10u-002
  slot. Inherit D-115/D-117 USB -> phone -> Wi-Fi conditions and all frozen D-067/
  D-116 gates. `10u-003` remains final.
- Added preflight: before artifacts/start, host physical Wi-Fi and physical Ethernet
  adapters other than the medium-0 USB/RNDIS tether path must be Disabled or absent.
  The check is read-only and prospective; the user's current disabled-driver statement
  is not substituted for fresh machine evidence.
- Reason: 008 is consumed after failed rollback/stop. A new immutable identity is
  required, and eliminating alternate host network paths makes the selected transport
  independently falsifiable without relabeling 008.
- Alternatives: reuse 008, advance final 003, use host Wi-Fi, physical Ethernet or
  mobile data, or defer replacement. Reuse/final-slot advancement and host Wi-Fi are
  rejected; the user selected the same USB/phone-Wi-Fi path with stricter isolation.
- Benefit: provenance stays per-attempt and competing host Ethernet/Wi-Fi paths fail
  before mutation. Transport continuity remains auditable before and after runtime.
- Trade-off/limits: disabled adapters can reduce recovery options; phone upstream is
  still operator-declared, route loss or Engine failure may recur, and isolation does
  not prove causal equivalence with Ethernet normals. No device mutation is performed.
- Counts/authority: D-067 remains 10u 1/3, 15u 2/3 (3/6). No Dataset/headroom inclusion,
  runtime, reset, Docker restart, Engine investigation, retry, fault or new replacement
  after 009 is authorized by preparation.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-009-preregistration.md`.

## D-119 - Close invalid/incomplete normal 009 after active-run identity rejection

- Status: **User-approved academic closure on 2026-10-01.**
- Decision: classify `ob-netdelay-500m-normal-10u-009` invalid/incomplete, permanently
  close its ID, exclude it from Dataset and D-067 headroom inputs, and restore the
  original replacement slot to null pending a separate prospective decision.
- Direct evidence: the D-118 host/source/profile preflight passed and base deployment
  completed, but observability still reported closed predecessor `008`. The 009
  active-run verifier rejected the Collector ConfigMap before warm-up or baseline.
- Scientific interpretation: no latency, manifestation or headroom conclusion exists.
  This is a provenance/identity gate failure, not evidence about USB/phone-Wi-Fi
  performance or equivalence. No fault was injected.
- Closure: rollback passed; stop exit was 0; profile components were Stopped; the
  container was exited/137 with OOMKilled=false; host event deltas were 0/0/0; and
  the USB/RNDIS path retained the same adapter/driver identity through closure.
- Alternatives considered: reuse 009, accept the base deployment as a normal sample,
  repair evidence retroactively, or immediately name another replacement. Reuse and
  retroactive acceptance violate immutable-ID and active-run provenance gates; a new
  identity requires its own prospective decision.
- Benefits/trade-offs: fail-closed provenance prevents telemetry from being attributed
  to the wrong incident, at the cost of consuming an attempt before measurement.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6). No replacement, runtime,
  reset, retry, fault, Dataset inclusion or headroom calculation is authorized.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-009-report.md`;
  seven original files sealed by manifest SHA-256
  `d07b38bbb5669c382d24b0a6f540d7c1fb11a2b331aa8bbfc737346c85c1669f`.

## D-120 - Preregister normal 010 with pre-runtime static run-ID congruence

- Status: **User-approved repository preparation on 2026-10-01; runtime separate.**
- Decision: preregister `ob-netdelay-500m-normal-10u-010` at the original 10u-002
  replacement slot under unchanged D-067/D-115/D-116/D-118 scientific, transport and
  complete-closure conditions. `10u-003` remains final.
- Tooling decision: bind the three Kustomization and four observability identity fields
  to 010. Before Python validation, artifacts, host preflight or Minikube start, require
  a static verifier to observe exactly those seven 010 values and no foreign
  network-delay-normal identity. Live active-run verification remains mandatory.
- Reason: 009 was consumed because repository config remained at 008 and the mismatch
  was detected only after deployment. The new gate moves this deterministic provenance
  check ahead of irreversible run-ID consumption.
- Alternatives: update only the seven values, generate a temporary deployment bundle
  dynamically, or reuse 009. Value-only replacement permits recurrence; dynamic
  rendering expands the execution architecture; reuse violates immutable identity.
- Benefit: a config mismatch now rejects artifact-free, leaving 010 unconsumed.
- Trade-offs/limits: exact 3+4 counts are intentionally coupled to current manifests
  and must be updated if observability layout changes. Static congruence does not prove
  the live ConfigMaps, pods or Prometheus runtime loaded the expected identity.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6). Preparation authorizes no
  runtime, retry, reset, fault, Dataset inclusion, headroom calculation or ladder cell.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-010-preregistration.md`.

## D-121 - Operator-reported mentor extension confirms evidence-based schedule

- Status: **Prospective governance decision recorded 2026-10-02; runtime remains separate.**
- Decision: treat D-116's evidence-based, no-calendar-deadline preparation policy as
  mentor-confirmed for future work. The operator reports that the internship mentor
  granted additional time during the week of 2026-09-28 and agreed that progress will
  be governed by evidence milestones rather than a date target.
- Evidence basis: direct operator declaration in the D-120 execution conversation on
  2026-10-02. No independently archived written mentor message was supplied, so future
  reporting must describe this as operator-reported oral confirmation, not documentary
  proof. The operator will request a consolidated mentor report at a later milestone.
- Reason: D-116 removed the calendar gate by user decision but explicitly did not claim
  mentor approval. Recording the later mentor conversation resolves that authority gap
  without rewriting D-116 or historical deadline evidence.
- Alternatives considered: retain the expired calendar stop, require a written mentor
  artifact before any preparation, or silently reinterpret D-116. The reported mentor
  confirmation is recorded prospectively; silent reinterpretation and retrospective
  relabeling are rejected.
- Trade-offs/limits: oral provenance is weaker than an archived written statement and
  remains falsifiable only through later mentor confirmation. This decision changes
  schedule authority only; it does not relax scientific validity, host safety, immutable
  run IDs, complete closure, manual/no-retry execution, or separate runtime approval.
- Expected benefit: schedule governance and mentor-report provenance are explicit while
  preparation can continue against unchanged evidence thresholds.
- Scope: D-120 normal 010 may proceed only from a clean merged revision with fresh host,
  phone and background-load evidence plus explicit runtime approval. No fault, reset,
  retry, deletion, Docker restart, Dataset inclusion or D-067 count change is authorized.

## D-122 - Close invalid/incomplete normal 010 after Minikube SSH bootstrap failure

- Status: **Execution evidence closed on 2026-10-02 after the separately approved
  single D-120 run.**
- Decision: classify `ob-netdelay-500m-normal-10u-010` invalid/incomplete, permanently
  close its ID, exclude it from Dataset and D-067 headroom inputs, and restore the
  original replacement slot to null pending a separate prospective decision.
- Direct evidence: the merged-revision, static 3+4 identity, source, stopped-profile,
  USB/RNDIS route, adapter-isolation, host-health and operator-declaration gates passed.
  During `deploy_base`, Minikube repeatedly failed SSH authentication while restarting
  the existing Docker container. No workload, pod, warm-up or baseline evidence exists.
- Operational intervention: the configured six-minute host-start bound did not return.
  After more than eleven minutes of the same logged authentication failure, PID 18652
  was independently identified as the Minikube child and only that child was stopped.
  This allowed the parent runner's fail-closed cleanup to execute; it was not a retry.
- Scientific interpretation: no latency, manifestation, headroom or transport-performance
  conclusion exists. The observed failure is limited to Minikube/bootstrap SSH state.
  No fault was injected.
- Closure: rollback recorded `rollback_apply_failed`, but stop exit was 0; profile
  components were Stopped; the container was exited/130 with OOMKilled=false; host
  event deltas were 0/0/0; and the USB/RNDIS route remained present and stable.
- Alternatives considered: wait indefinitely, terminate the whole runner, reuse 010,
  accept bootstrap activity as a normal sample, or immediately repair/reset and retry.
  Targeted child termination preserved runner cleanup; all reuse, acceptance, repair,
  reset and retry alternatives are rejected under the immutable-ID/no-retry contract.
- Benefits/trade-offs: fail-closed closure prevents a bootstrap failure from becoming
  scientific evidence, at the cost of consuming 010 without a measurement window.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6). No successor, runtime,
  repair, reset, deletion, Docker restart, fault, Dataset inclusion or headroom
  calculation is authorized.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-010-report.md`;
  seven original files sealed by manifest SHA-256
  `0b6b226f9bbee094a4913c0c25465622ac3bc1a10885f91dab62636b64773e57`.

## D-123 - Post-repair bootstrap state-consistency diagnostic 004

- Status: **Completed valid operational diagnostic on 2026-10-04.**
- Decision: preregister unique operational diagnostic
  `ob-k8s-bootstrap-state-consistency-004` to test the D-122 SSH-repair state before any
  successor normal is considered. The already approved narrow repair copied the preserved
  container-matching SSH pair into the exact selected state root and retained the displaced
  pair in a timestamped backup; it did not start Minikube or prove bootstrap success.
- Prospective gate: invocation must explicitly name the runtime state root and repair backup.
  Before artifacts/start, verify both private/public pairs, the frozen installed and backup
  public hashes/fingerprints, backup containment, an exited container, exactly one authorized
  key matching installed but not backup, and no key-material disclosure. Mismatch is
  artifact-free and leaves 004 unconsumed.
- Reason: D-122 exposed an SSH authentication failure and read-only diagnosis found state-root/
  container key-provenance mismatch. A bounded post-repair diagnostic is needed before the
  scientific normal path can be reconsidered.
- Alternatives considered: reset/delete the profile, retry 010, start a successor normal,
  accept file congruence as live proof, or run the older 003 identity. These either destroy
  preserved state, violate immutable identity, skip causal isolation, overclaim evidence, or
  reuse a closed ID.
- Trade-offs: preserving the profile retains diagnostically useful partial state but may retain
  other inconsistencies; exact hashes intentionally bind 004 to this repair and reduce reuse.
  Even a valid result cannot prove a unique D-122 root cause.
- Expected benefit: separate static repair provenance from live bootstrap behavior while keeping
  destructive reset, application deployment and scientific collection out of scope.
- Scope/authority: inherit D-083/D-084 Docker/v1.34.0/4 CPU/6144 MiB/32 GiB/containerd/420/5,
  state-capture, stop, host-health, verifier and seal gates. Delete/reset/clean, application,
  workload, proxy/toxic, fault and Dataset/headroom inclusion are forbidden. D-067 remains 3/6.
  Preparation or merge does not authorize live execution or a successor normal.
- Evidence: `p0-env/artifacts/P2-KUBERNETES-BOOTSTRAP-STATE-CONSISTENCY-DIAG-001/ob-k8s-bootstrap-state-consistency-004-preregistration.md`.
- Runtime outcome: the user explicitly approved merge revision
  `0e6a30eb4e7a55c906dba23118df1b991bf766b7` with the exact runtime-state and
  timestamped repair-backup roots. The artifact-free SSH provenance gate passed with both
  pairs valid, one authorized key matching installed and not backup, and no key material
  disclosed. Minikube start exited `0`, the live container was observed, both state captures
  exited `0`, and the classification is `bootstrap_start_succeeded_observed`. Stop left the
  container exited/130 with OOM false; host deltas are 0/0/0. Semantic verification and the
  18-file offline replay passed with manifest SHA-256
  `eb2f3e0678e74b17ebcfeec8bf5c5f511aa89a941040fe86856f57458697e4ca`.
- Interpretation/authority after runtime: this supports bootstrap success for the exact repaired
  preserved state only. It does not establish the unique cause of D-122, qualify a successor
  normal, or authorize application, workload, reset/delete/clean, fault or scientific runtime.
  `004` is consumed and closed; Dataset/headroom remain excluded and D-067 remains 3/6.

## D-124 - Preregister manual USB phone-Wi-Fi successor normal 011

- Status: **User-approved repository preparation on 2026-10-04; live runtime separate.**
- Decision: preregister unique `ob-netdelay-500m-normal-10u-011` for the null replacement
  position of the original randomized D-067 `10u-002` slot. `10u-003` remains final and all
  consumed 10u IDs 002 and 004 through 010 remain closed.
- Reason: D-122 closed 010 before workload or scientific measurement, while D-123 later
  validly observed bootstrap success for the exact repaired preserved state. D-123 removes
  the immediate bootstrap-success uncertainty for that state but does not itself authorize a
  scientific normal; a separately preregistered identity is required.
- Alternatives considered: reuse 010, promote final 003, leave the slot null indefinitely,
  switch transport, reset/delete the profile, or launch 011 without repository preparation.
  These respectively violate immutable identity, randomized order, block the evidence plan,
  change the transport contract, destroy preserved state, or skip prospective gates.
- Frozen conditions: unchanged 10/1/1 workload, 500m/100m server, 100m no-toxic proxy,
  300/300 phases, 120/5 target stability, schema-v3 telemetry, frozen SLO/headroom method,
  rollback, host-health and final-receipt gates. Launch remains manual, single and no-retry.
- Transport/environment: retain `usb_tether_wifi`; physical host Wi-Fi and non-tether physical
  Ethernet must be Disabled or absent; require current USB/RNDIS route evidence, fresh
  `wifi_only_cellular_disabled` declaration and a nonempty background-load note. The operator's
  2026-10-04 statement is provenance, not a substitute for fresh runtime evidence.
- Static/provenance gates: exact clean merged revision, explicit runtime state root, clean pinned
  upstream source `5b3a712ab85ccb8f6f7cd5b720d36ba9a8d041eb`, absent 011 output roots, mentor-policy
  verifier and exact 3+4 active run-ID identity before artifacts or deployment.
- Trade-offs: another replacement preserves the original design and may complete the 10u set,
  but the long lifecycle can fail again and one valid result would still leave 10u at only 2/3.
  USB phone-Wi-Fi remains a recorded transport covariate, not Ethernet equivalence.
- Scope/authority: preparation changes the null effective slot to 011 but does not change accepted
  counts. D-067 remains 10u 1/3 plus 15u 2/3 (3/6). PR/merge authorizes no runtime, retry,
  reset/delete/clean, Docker restart, fault, Dataset inclusion or headroom calculation. Live 011
  requires a fresh explicit approval naming the merged revision, exact runtime state/source roots,
  transport declaration and background-load note.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-011-preregistration.md`.

## D-125 - Close invalid/incomplete normal 011 after Kustomize junction failure

- Status: **Execution evidence closed on 2026-10-04 after the separately approved
  single D-124 run.**
- Decision: classify `ob-netdelay-500m-normal-10u-011` invalid/incomplete, permanently
  close its ID, exclude it from Dataset and D-067 headroom inputs, and restore the
  original replacement slot to null pending a separate prospective decision.
- Direct evidence: the exact merged revision, static 3+4 identity, clean pinned source,
  stopped-profile, USB/RNDIS route, adapter-isolation, host-health, phone declaration and
  background-note gates passed. Minikube started, but `deploy_base` failed because
  Kustomize could not resolve the worktree source junction and returned an `evalsymlink
  failure` with `The system cannot find the path specified`. No workload, pod, warm-up,
  baseline or telemetry evidence exists.
- Scientific interpretation: this is a source-path portability/integration failure. It
  provides no latency, manifestation, headroom, application or USB transport-performance
  conclusion. No fault was injected.
- Verification gap: PowerShell preflight resolved the junction target and the static render
  fixture copied source into a physical temporary directory. Those checks did not falsify
  live Kustomize compatibility with the worktree junction.
- Closure: rollback recorded `rollback_apply_failed`, but stop exit was 0; profile
  components were Stopped; the container was exited/130 with OOMKilled=false; host event
  deltas were 0/0/0; and the USB/RNDIS route remained present and stable.
- Alternatives considered: reuse 011, accept bootstrap/deploy activity as a normal sample,
  relocate or copy source and retry immediately, reset/delete the profile, or select a
  successor within this closure. All are rejected because they violate immutable identity,
  change prospective execution conditions, destroy preserved state or exceed closure scope.
- Benefits/trade-offs: the fail-closed classification prevents an integration failure from
  becoming scientific evidence, at the cost of consuming 011 without a measurement window.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6). No successor, runtime,
  source repair/relocation, reset, deletion, Docker restart, fault, Dataset inclusion or
  headroom calculation is authorized.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-011-report.md`;
  seven original files sealed by manifest SHA-256
  `bda5bf378fccaa4c9798b3c4142b6ba0b8ac33486ef26576f0d0b8fb3e2d56d5`.

## D-126 - Source-bound normal deployment bundle portability gate

- Status: **User-approved repository preparation on 2026-10-04; runtime and successor
  selection remain separate.**
- Decision: replace the normal runner's implicit checkout-relative Online Boutique source
  edge with an explicit physical, absolute, pinned source root. Before artifacts or
  infrastructure, build a temporary physical bundle containing the pinned upstream base and
  the canonical `online-boutique`, `network-delay-design` and
  `network-delay-resource-compatibility` overlays. Rewrite exactly one source edge, render
  both base and final overlay, hash the bundle, and use those same verified paths for base
  apply, overlay apply and rollback. Junction/reparse-point source roots are rejected.
- Reason: D-125 proved that PowerShell source checks and a copied render fixture did not test
  the path Kustomize later consumed. The deploy input must be derived from the same physical
  source root that passed revision and cleanliness checks.
- Alternatives considered: a per-worktree physical clone duplicates ignored dependencies;
  running from the dirty primary checkout weakens code provenance; changing link type or
  disabling Kustomize load restrictions leaves the Windows path behavior unproven. The
  source-bound bundle extends the already accepted D-099 pattern with normal-overlay and
  rollback parity.
- Expected benefit: junction incompatibility, wrong revision, dirty source, multiple source
  references, render failure and post-build tampering fail before Minikube start. Bundle
  provenance makes the actual deploy input independently replayable. New normal metadata binds
  its path/hash, and finalization seals a receipt copy whose hash is cross-checked on replay.
- Trade-offs and limitations: temporary copying and repeated render verification add time and
  disk I/O. Static render does not prove Kubernetes readiness or scientific validity. The
  local `kubectl` render and later `minikube kubectl apply` remain separate executables, so
  live parity still requires a separately approved run and recorded versions.
- Scope/authority: no successor ID is selected; `ob-netdelay-500m-normal-10u-011` remains
  closed; the effective replacement slot remains null; D-067 remains 3/6. This decision
  authorizes repository tooling, tests, documentation and PR delivery only. It grants no
  reset/delete, Docker/Minikube start, workload, normal runtime, fault, Dataset inclusion or
  headroom calculation authority.
- Verification: `test-source-bound-normal-deployment-bundle.ps1` covers physical-source
  success plus junction, revision, dirty-source, multiple-edge and tamper negatives in
  PowerShell 7/5.1. `test-d125-source-bound-portability.ps1` verifies gate order, null slot
  no runtime authority and provenance sealing contracts. The normal-metadata suite includes a
  source-reference negative. A real-source static replay at pinned revision `5b3a712...`
  rendered both canonical base and resource overlay without contacting a cluster.

## D-127 - Preregister source-bound USB phone-Wi-Fi successor normal 012

- Status: **User-approved repository preparation on 2026-10-04; live runtime remains
  separately gated.**
- Decision: preregister unique `ob-netdelay-500m-normal-10u-012` at the original randomized
  D-067 `10u-002` replacement position. Keep `011` consumed/invalid, preserve `10u-003` as
  the final slot, and retain accepted counts at 10u 1/3 plus 15u 2/3 (3/6). Bind the active
  3+4 repository identities and effective sequence slot to 012 while leaving
  `execution_authorized=false`.
- Reason: D-125 closed 011 before scientific measurement because Kustomize could not traverse
  the worktree junction. D-126 prospectively binds the verified physical pinned source to the
  actual base, overlay and rollback inputs. A new immutable identity is therefore required to
  collect the still-missing normal without relabeling or reusing 011.
- Alternatives considered: reuse 011; leave the slot null; run from the dirty primary checkout;
  change transport; or stop normal collection at 3/6. Reuse violates immutable provenance,
  dirty-primary execution weakens revision evidence, transport change creates a new comparison
  boundary, and stopping now leaves the preregistered headroom calculation underpowered. Deferral
  remains scientifically permissible but was not selected.
- Frozen contract: inherit D-067/D-115/D-116/D-117/D-118/D-120/D-124 and D-126 without changing
  workload, seed, 500m/100m resources, no-toxic topology, frozen SLO, durations, complete closure,
  USB/RNDIS adapter isolation, fresh `wifi_only_cellular_disabled` declaration, background-load
  note, manual/no-retry behavior, physical pinned source revision or provenance sealing.
- Expected benefit: 012 can fail closed before artifacts on identity, transport, source or bundle
  mismatch; if separately authorized and completely valid, it may fill the missing 10u slot while
  preserving direct comparability and independently replayable deployment provenance.
- Trade-offs and limitations: D-126 static success does not prove live Minikube/Kustomize parity,
  application readiness, transport stability or scientific validity. USB phone-Wi-Fi remains a
  recorded covariate. Any failure after artifact/runtime entry consumes 012, and one valid 012
  would advance accepted normals only to 4/6.
- Scope/authority: repository config, preregistration, deterministic tests, canonical documents,
  commit, push and PR delivery are authorized. Docker/Minikube start, reset/delete/clean, retry,
  workload, normal runtime, fault, Dataset inclusion and headroom calculation are not authorized.
  A later live request must name the merged D-127 revision, exact runtime-state root, exact physical
  source root, transport declaration and background-load note, and must pass all gates afresh.
- Verification: exact identity has no pre-D-127 working-tree, Git-history or artifact match;
  `verify-static-run-id-config.ps1` must observe exactly 3+4 012 occurrences; decision-input,
  runner, metadata, D-126 bundle, mentor-policy and negative gate-order fixtures must pass without
  starting infrastructure.

## D-128 - Close invalid/incomplete normal 012 after deployment availability timeout

- Status: **Execution evidence closed on 2026-10-05 after the separately approved single
  D-127 run.**
- Decision: classify `ob-netdelay-500m-normal-10u-012` invalid/incomplete, permanently close
  its ID, exclude it from Dataset, D-067 and headroom inputs, and restore the original effective
  replacement slot to null pending a separate prospective decision.
- Reason: all artifact-free source, identity, transport, host, Docker and stopped-profile gates
  passed, and Minikube plus source-bound base apply began. The bounded all-deployment Available
  gate nevertheless timed out before warm-up, baseline or telemetry. An old
  recommendationservice pod remained Running/Terminating with a 2026-10-01 deletion timestamp;
  rollback generation 17 remained unobserved at generation 16 and the bounded rollback rollout
  also timed out. These observations identify a lifecycle/controller-state boundary but do not
  prove one unique root cause.
- Alternatives considered: count ready-looking pods as success, delete the stuck pod/finalizer,
  repair the controller and retry 012, reset/delete the profile, or choose a successor inside this
  closure. All are rejected: the availability gate is binding, intervention would change the
  preregistered lifecycle, immutable IDs cannot be retried, destructive state changes exceed
  authority, and successor choice requires a new prospective decision.
- Expected benefit: fail-closed classification prevents bootstrap/controller behavior from being
  misrepresented as a normal latency sample and preserves the exact environment covariates.
- Trade-offs and limitations: 012 is consumed without a scientific window. The evidence supports
  the observed timeout and stuck lifecycle state, but not a unique controller, networking,
  background-load or application root cause.
- Closure: stop exit was 0; profile components were Stopped; container state was exited/130 with
  OOMKilled=false; host deltas were 0/0/0; USB/RNDIS remained the effective route. Eight original
  files are sealed by manifest SHA-256
  `3057a395f16e9fb2f8ab9d8d02e4d5f4610f13a28d413b5d10f1e36c86ca872a`.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6); effective replacement slot is null.
  No successor, repair, pod/finalizer mutation, source change, reset/delete, retry, runtime, fault,
  Dataset inclusion or headroom calculation is authorized.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-012-report.md`.

## D-129 - Preregister a non-mutating lifecycle-state diagnostic after D-128

- Status: **Repository tooling prepared and deterministically tested on 2026-10-05; runtime remains unauthorized.**
- Decision: preregister the unique operational diagnostic
  `ob-k8s-lifecycle-state-diagnostic-001` before any successor normal is selected. Its only
  purpose is to test whether the exact preserved Minikube state exposes the stale
  recommendationservice lifecycle/controller observations seen during 012. It is not a normal
  run, repair attempt, reset, or scientific fault run.
- Reason: 012 observed an old Running/Terminating recommendationservice pod and deployment
  generation 17 with observedGeneration 16, but the sealed evidence does not establish a unique
  cause. Directly selecting another normal could consume another immutable ID before this state
  boundary is understood.
- Prospective diagnostic contract: before artifacts or start, require the exact clean merged
  revision, an explicitly resolved runtime-state root, absent diagnostic outputs, Docker readiness,
  the preserved profile Stopped, sufficient free space, and a fresh host-event boundary. Any
  mismatch is artifact-free and leaves the diagnostic ID available. A later separately approved
  execution may start only the preserved profile, perform no Kustomize/apply/restart/workload or
  scientific action, capture structured node/deployment/ReplicaSet/pod/event state plus relevant
  controller and container state, then stop the profile, close host evidence, verify semantics and
  seal the artifact. Any failure after the artifact/start boundary consumes the ID.
- Forbidden mutations: no pod/deployment/ReplicaSet patch or delete, no finalizer removal, no
  rollout restart, no apply, no source/config change, no profile reset/delete/clean, no Docker
  restart, no workload, proxy/toxic, fault, telemetry window, or successor-normal execution.
- Outcome classes: `stale_lifecycle_state_observed`, `lifecycle_state_not_reproduced`, or
  `diagnostic_incomplete`. None proves a unique root cause or authorizes repair. A valid result is
  operational evidence only.
- Alternatives considered: immediately preregister a successor normal, mutate the stuck object,
  reset/rebuild the profile, or stop normal collection at 3/6. Immediate successor and mutation
  risk another invalid run or destroy the preserved state; reset changes the execution context;
  stopping remains available after the diagnostic evidence is reviewed.
- Expected benefit: separates observation from intervention and preserves a falsifiable record of
  whether the stopped preserved state reproduces the D-128 lifecycle boundary.
- Trade-offs and limitations: starting the preserved profile is itself a state transition and may
  change timing-sensitive controller state. Absence on replay does not disprove the earlier
  observation, and presence does not identify the responsible component without a later decision.
- Counts/authority: Dataset v1, D-067 and headroom remain unchanged at 10u 1/3 plus 15u 2/3
  (3/6); the effective replacement slot remains null. Repository preparation or merge authorizes
  no runtime, repair, successor, reset/delete, pod/finalizer mutation, or fault.
- Tooling verification: the observation-only runner, pure classification contract, semantic
  verifier and fixture/static tests pass under PowerShell 7 and Windows PowerShell 5.1. Positive
  fixtures cover stale-state and not-reproduced classifications; negative checks reject wrong
  deployment identity, mutation claims, forbidden command paths and gate-order drift. These tests
  exercise no Docker, Minikube or Kubernetes runtime.

## D-130 - Close the D-129 lifecycle-state diagnostic as valid operational evidence

- Status: **Completed on 2026-10-06; valid operational diagnostic, Dataset/D-067 excluded.**
- Decision: close the single approved `ob-k8s-lifecycle-state-diagnostic-001` execution with
  classification `stale_lifecycle_state_observed`, permanently consume its ID, preserve its
  original 20-file seal, and make no repair or successor decision.
- Reason: at merged revision `aad661da54f35c5c6c6eb409896a5e7d8804d9e1`, the exact preserved
  state showed recommendationservice deployment generation 17 versus observedGeneration 16 and
  one old Running/Terminating pod among two recommendationservice pods. This satisfies the
  preregistered stale-state predicate but does not establish why the state existed.
- Alternatives considered: declare a controller root cause, remove the pod/finalizer, restart or
  apply the deployment, reset/delete the profile, rerun the diagnostic, or select another normal.
  All are rejected because controller logs were not available, the evidence is observational,
  mutation would destroy the preserved boundary, the ID is immutable, and successor choice needs
  a separate prospective decision.
- Expected benefit: D-128's lifecycle observation is independently reproduced without mixing
  diagnosis with intervention, while the sealed object state remains falsifiable.
- Trade-offs and limitations: preserved-profile start is a state transition. Controller-manager
  log capture returned exit 1 because Kubernetes required authentication; historical event data
  cannot supply unique causality. Operator phone-upstream and background-load statements remain
  outside-seal context, not host-verified causal facts.
- Closure: start and stop exits were 0; semantic replay passed; final profile components were
  Stopped; container was exited/130 with Running=false and OOMKilled=false; host deltas were
  0/0/0. The 20-file manifest SHA-256 is
  `85118c5235cfb3f14d4b52fa90bc17f068c3e258be259ff496e286fa911b0db7`.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6); the replacement slot remains null.
  No retry, repair, mutation, successor, reset/delete, runtime, Dataset/headroom inclusion or
  fault is authorized.
- Evidence: `p0-env/artifacts/P2-KUBERNETES-LIFECYCLE-STATE-DIAG-001/ob-k8s-lifecycle-state-diagnostic-001-report.md`.

## D-131 - Preregister recoverable clean reconstruction after D-130

- Status: **User-approved repository preparation on 2026-10-06; runtime and profile deletion remain unauthorized.**
- Decision: preregister unique operational identity `ob-k8s-clean-reconstruction-001` to test
  whether an exact-profile clean reconstruction restores stable system-only Kubernetes bootstrap
  after D-130. Before deletion, it must create and independently verify an external backup root
  containing the explicit runtime-state tree and a compressed read-only archive of the exact
  Docker volume. It is not an application, normal, incident or fault run.
- Reason: D-128 and D-130 independently observed the stale recommendationservice lifecycle
  predicate in the preserved profile. A direct successor normal would risk another immutable ID;
  a targeted pod/finalizer repair lacks unique-cause evidence. Clean reconstruction changes the
  state boundary explicitly and keeps bootstrap separate from application convergence.
- Prospective gates: require the exact merged revision supplied at invocation, a clean tree,
  explicit absolute runtime-state and absent external backup roots, absent artifact output,
  Docker readiness, the exact profile and container Stopped, matching docker/v1.34.0/containerd
  config, exact volume identity, and enough backup-drive space for the observed state plus volume
  while retaining at least 15 GiB. Require separate execution and destructive-delete approvals.
- Backup/delete order: copy the runtime state, archive the exact volume read-only, bind source
  container/volume identities, every state-file SHA-256 and archive SHA-256 in evidence, verify
  the archive is readable, bind D-130's sealed manifest hash, and pass the independent backup
  verifier before `minikube delete`. Then verify container and volume absence before starting the
  unchanged v1.34.0/4 CPU/6144 MiB/32 GiB/containerd profile for 180 seconds at 5-second cadence.
- Alternatives considered: stop collection at 3/6, target the stale pod/finalizer, reuse D-085,
  or select another normal immediately. Stopping remains possible but cannot satisfy D-116;
  targeted mutation is not causally justified; D-085 is closed and lacked today's exact-root/
  recoverable-backup gates; another normal would mix infrastructure recovery with science.
- Expected benefit: destructive reconstruction becomes reversible in evidence terms and
  falsifiable through exact inputs, verified backup, absence proof, bounded stability, stopped
  closure, host-health evidence, semantic replay and immutable sealing.
- Trade-offs and limitations: a backup does not make deletion risk-free, and a successful clean
  bootstrap would support recoverability without proving why stale state arose. Backup capacity
  may block execution before artifacts. Any artifact-bound failure consumes the ID and must not
  trigger an automatic restore or retry. The external backup contains Kubernetes credentials and
  other sensitive runtime state; it must remain outside Git/evidence and be access-restricted.
- Non-authorizing preparation snapshot: on 2026-10-06, the state tree was 1,028,824,546 bytes,
  Docker reported the profile volume as 3.155 GB, the backup drive had 16,475,324,416 free bytes,
  and the conservative gate required 20,522,607,361 bytes. The 4,047,282,945-byte shortfall would
  fail before artifact creation. These values are drift-prone and must be recomputed after merge;
  they authorize neither cleanup nor execution.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. Repository preparation and merge grant no successor, no application deployment, no
  workload, no fault, no Dataset/headroom inclusion, no runtime, and no profile deletion.
- Verification: PowerShell 7 and 5.1 parser/static/fixture tests must prove approval and root
  gates, backup-before-delete ordering, backup tamper rejection, authority denial, stopped/host
  closure, and absence of normal-runner identity leakage without invoking Docker or Minikube.

## D-132 - Require an access-restricted external backup boundary before D-131 reconstruction

- Status: **Repository preparation only on 2026-10-06; external backup creation, runtime and profile deletion remain unauthorized.**
- Decision: the D-131 runner must reject the external backup parent before artifacts unless its
  Windows DACL is inheritance-protected and contains exactly three explicit allow entries:
  full control for the current operator SID, Local System (`S-1-5-18`) and built-in
  Administrators (`S-1-5-32-544`). A separate initializer may create an empty parent or verify an
  existing compliant parent, but must fail closed rather than rewrite a pre-existing
  non-compliant ACL. The reconstruction child must remain absent before execution; after the
  artifact boundary it inherits only the restricted parent ACL, is immediately made
  inheritance-protected with the same exact entries, and is independently verified before any
  sensitive state is copied. ACL claims are recorded in the operational manifest, while the
  backup contents remain outside Git and sealed evidence.
- Reason: the proposed `D:\Makale-Reconstruction-Backups` parent inherits `Authenticated Users`
  Modify access from `D:\`. D-131 identifies the backup as sensitive because it contains
  Kubernetes credentials; merely calling `New-Item` would preserve an access path wider than the
  decision allows.
- Alternatives considered: accept drive inheritance, add a post-copy ACL fix, place the backup
  in the repository/artifact, or silently repair any existing parent. Drive inheritance and
  post-copy repair expose sensitive bytes too broadly; Git/artifact storage violates D-131; and
  silently rewriting an existing directory can change unrelated operator data or permissions.
- Expected benefit: the permission boundary is machine-checkable before the immutable artifact
  and destructive-delete edges, and the independent backup verifier can falsify ACL drift before
  deletion.
- Trade-offs and limitations: Windows ownership still gives the owner permission-management
  powers, members of Administrators remain intentionally trusted, and ACL checks do not encrypt
  data at rest or prove that earlier copies never existed. Initializing the parent is an external
  filesystem mutation requiring explicit scope; PowerShell 7 and Windows PowerShell 5.1
  regression tests cover compliant, inherited, extra-principal and unsafe-existing fixtures.
- Authority: this preparation does not create the real parent/child, consume the reconstruction
  ID, start Docker/Minikube, delete/reset a profile, restore a backup, deploy an application,
  select a successor, run workload/fault work, or change Dataset/D-067/headroom (still 3/6).

## D-133 - Close D-131 as an incomplete reconstruction after the frozen sample-count gate

- Status: **Completed on 2026-10-13; invalid/incomplete operational reconstruction,
  Dataset/D-067 excluded.**
- Decision: permanently consume `ob-k8s-clean-reconstruction-001`, preserve its original sealed
  artifact and ACL-restricted external backup, and classify the one approved execution as
  `reconstruction_incomplete` with failure `clean_reconstruction_stability_not_supported`.
  Do not reinterpret 29 healthy samples as the preregistered minimum of 30, retry the identity,
  edit its evidence, automatically restore the backup, or select a successor.
- Reason: at exact merged revision `814c83308b6616277ae07428ea07ebe44a2d0a76`, the restricted
  parent/child ACL and independent state/volume backup verification passed before deletion. The
  exact old container and volume were then proven absent, unchanged system-only Minikube start
  exited 0, and all 29 collected status samples were healthy. The runner nevertheless required
  at least 30 samples. Status-command time plus the fixed five-second sleep produced a mean
  inter-sample interval of about 6.35 seconds, so only 29 samples fit inside the 180-second
  deadline. The frozen gate therefore failed even though no unstable sample was observed.
- Alternatives considered: accept 29/29 as success, rerun the same ID, extend or relabel the
  sealed artifact, automatically restore the old state, or declare clean reconstruction as the
  stale-state root cause. All are rejected because they would change a prospective threshold
  after seeing the result, violate identity/evidence immutability, exceed restore authority, or
  claim causality that this intervention cannot establish.
- Expected benefit: the closure separates a measurement-scheduling shortfall from Kubernetes
  instability, preserves the successful backup/delete safety chain, and prevents a superficially
  healthy trace from being promoted into unsupported recoverability or scientific evidence.
- Trade-offs and limitations: the run does not answer whether a separately preregistered clean
  reconstruction would satisfy a corrected sampling contract. The external backup remains
  sensitive and is not evidence of a tested restore. Twenty-nine stable observations, a Ready
  node and successful kube-system captures are descriptive only under this failed gate.
- Prospective options, not yet selected: a new decision may require exactly 30 completed samples
  independent of wall-clock duration; schedule 30 samples against monotonic target timestamps
  while recording lateness; or retain a duration contract with enough preregistered margin for
  command overhead. Any option needs a new identity, explicit acceptance semantics, fixture
  updates, canonical merge, fresh live gates and fresh runtime/reset approval.
- Closure evidence: backup verification passed for 37 state files and volume SHA-256
  `e986a5cfcffc56117d59fa2640acf2e0c3314ed5d0be783653a2a59e16010de3`; delete-absence proof
  and start exit 0 passed; final profile components were Stopped; the container was exited/130,
  Running=false and OOMKilled=false; host deltas were 0/0/0. Offline verification passed for the
  23-file seal with manifest SHA-256
  `bc97ddb3ee38077de9cb2ec3f031ac78b9fb07f0a3265151de28b883b11417d9`.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. No retry, restore, successor, application, workload, fault, Dataset/headroom inclusion,
  new reconstruction identity or further profile deletion is authorized.

## D-134 - Preregister monotonic target-time sampling for a new clean reconstruction

- Status: **User-approved repository preparation on 2026-10-13; runtime, backup creation and
  profile deletion remain unauthorized.**
- Decision: preregister `ob-k8s-clean-reconstruction-002` as a new identity under gate
  `P2-KUBERNETES-CLEAN-RECONSTRUCTION-002`. Replace D-131's command-duration-plus-sleep loop with
  a monotonic target-time schedule over the half-open window `[0,180)` seconds: targets at
  0, 5, 10, ..., 175 seconds, for exactly 36 planned and required observations. Each observation
  records its target index/time, monotonic start/completion time and lateness. Success requires
  36/36 stable observations, each starting strictly less than 5,000 ms after its target, completed
  by a separately recorded 210-second operational timeout.
  The consumed `001` identity is rejected by the prospective runner.
- Reason: D-133 showed 29/29 healthy samples but failed the frozen minimum-30 gate because each
  status command was followed by a new five-second sleep, making the mean interval about 6.35
  seconds. Anchoring waits to a monotonic clock includes command overhead in the cadence instead
  of accumulating it. Requiring every planned target is stronger and less ambiguous than a
  minimum count inside a drifting wall-clock loop.
- Alternatives considered: require only 30 completed samples without duration semantics; retain
  the old loop but extend the duration; accept a lower retrospective count; or retry `001`.
  Exact-count-only weakens the 180-second coverage; extending the old loop preserves cumulative
  drift; retrospective acceptance violates D-133; and `001` is immutable and consumed.
- Expected benefit: target identity and lateness become falsifiable evidence, status-command
  overhead no longer lengthens every cadence interval, and the verifier can replay both the
  historical D-131 contract and the new D-134 contract without confusing them.
- Trade-offs and limitations: the current profile is the clean/stopped output of D-133, not the
  original stale D-130 state. A future `002` can test the new sampling contract and another clean
  reconstruction only; it cannot prove stale-state repair, reproduce D-128/D-130, or establish a
  unique cause. The 210-second bound limits operational completion but is not an extension of the
  `[0,180)` observation window. Scheduling does not guarantee the host will meet targets; lateness
  remains recorded, and any target with lateness greater than or equal to 5,000 ms, any missing
  target or any unstable target fails closed.
- Prospective gates: bind D-133's 23-file manifest SHA-256
  `bc97ddb3ee38077de9cb2ec3f031ac78b9fb07f0a3265151de28b883b11417d9`, exact merged code,
  clean tree, explicit runtime and new external backup-child roots, absent `002` artifact/backup,
  protected D-132 parent/child ACL, capacity, exact stopped profile/configuration, independent
  backup verification before exact deletion, absence proof, mandatory stop/host closure,
  semantic verification and immutable sealing. Require fresh separate execution and destructive
  reset approval after merge.
- Counts/authority: repository preparation creates no runtime or sample. D-067 remains 10u 1/3
  plus 15u 2/3 (3/6), and the replacement slot remains null. No backup child, artifact, profile
  deletion, retry/restore, successor, application, workload, fault or Dataset/headroom inclusion
  is authorized.

## D-135 - Close D-134 reconstruction as incomplete after early target starts

- Status: **Executed once with fresh separate backup/execution and destructive-reset approval on
  2026-10-14; closed invalid/incomplete and immutable.**
- Decision: consume `ob-k8s-clean-reconstruction-002` and classify it as
  `reconstruction_incomplete` with failure `monotonic_schedule_sample_started_before_target`.
  Preserve the ACL-restricted external backup and 21-file sealed artifact without retry, restore,
  evidence edit or retrospective relaxation of the no-early-start rule.
- Reason: exact merged revision `9a5fdd3f9508a16ec4a9e24f31013927643088b1`, D-133 seal,
  protected parent/child ACL, capacity, backup verification, exact delete/absence and clean start
  gates passed. All 36 status observations were healthy and the last completed at
  `176532.5412 ms`, but target 29 started at `144996.1535 ms` for the `145000 ms` target and target
  35 started at `174997.7731 ms` for the `175000 ms` target. Starting before an absolute target is
  explicitly forbidden even when computed lateness is zero and all component states are healthy.
- Alternatives considered: treat sub-four-millisecond early starts as timer noise, round elapsed
  time before comparison, rerun `002`, edit the sealed evidence, restore automatically, or select
  a successor. Each would change the prospective contract after observing the result, violate
  identity/evidence immutability, or exceed the approved scope.
- Expected benefit: the closure demonstrates that monotonic-clock scheduling is falsifiable at
  millisecond resolution and keeps a healthy system trace from being promoted across a failed
  timing gate.
- Trade-offs and limitations: the evidence does not establish why `Start-Sleep` returned before
  two targets, whether another waiting primitive would prevent it, or whether a future corrected
  implementation would pass. No causal conclusion or repair claim is supported.
- Closure evidence: backup verification passed for 35 state files and volume SHA-256
  `0ee72e858f7e652e19c97c99d1c907e8abd28451c551a9a7d2e811f1edc13f3b`; 36/36 samples reported
  Running/Configured states; maximum recorded lateness was `1890 ms`; final profile components
  were Stopped; container exit was 130 with OOMKilled false; host deltas were 0/0/0. Semantic
  verification and offline verification passed for the 21-file manifest SHA-256
  `9a4b1cf5f854051656bef5e101137982a2ddc06862223d8a6010d5657d75c67e`.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. No retry, restore, successor, new reconstruction identity, application, workload, fault,
  Dataset/headroom inclusion or further profile deletion is authorized.

## D-136 - Preregister guarded monotonic sampling for a new clean reconstruction

- Status: **User-approved repository preparation after PR #157 merged on 2026-10-14; runtime,
  backup creation and profile deletion remain unauthorized.**
- Decision: preregister `ob-k8s-clean-reconstruction-003` under gate
  `P2-KUBERNETES-CLEAN-RECONSTRUCTION-003`, with D-135 and its 21-file manifest SHA-256
  `9a4b1cf5f854051656bef5e101137982a2ddc06862223d8a6010d5657d75c67e` as predecessor.
  Retain the half-open `[0,180)` schedule at 0, 5, 10, ..., 175 seconds, exactly 36/36 stable
  observations, strict start lateness below 5,000 ms and the separate 210-second completion bound.
  Add a guarded monotonic wait: after every requested sleep, re-read `Stopwatch` and do not begin
  the status sample until elapsed time is at or beyond its target. Record the wait strategy, guard
  result and recheck count in every observation. Reject consumed `002` at the runner boundary.
- Reason: D-135 showed that `Start-Sleep` may return a few milliseconds before its requested
  absolute target. A single sleep therefore cannot itself prove the no-early-start invariant.
  Rechecking the same monotonic clock immediately before sampling enforces the already selected
  lower bound without weakening or rounding it.
- Alternatives considered: accept or round sub-millisecond/low-millisecond early starts; add a
  retrospective tolerance; busy-spin continuously until the target; retry `002`; or restore the
  prior backup. Rounding/tolerance weakens the observed D-134 rule after evidence; busy-spinning
  adds avoidable CPU perturbation; retry violates identity immutability; restore is outside scope.
- Expected benefits: early wake-ups are handled prospectively, each wait is independently
  replayable from explicit guard evidence, the 002 artifact remains unchanged and replayable, and
  a future live run fails closed if any sample still begins before its target.
- Trade-offs and limitations: the guard can require multiple short sleeps and does not guarantee
  host scheduling, `<5,000 ms` lateness, 36 stable payloads or completion by 210 seconds. It cannot
  prove stale-state repair, unique causality, application readiness or scientific validity. Only a
  future separately authorized live run can test the operational contract.
- Prospective gates: exact merged revision and clean tree; new absent `003` artifact and external
  backup child; exact runtime root/profile; stopped state and frozen configuration; protected
  D-132 parent/child ACL; capacity; predecessor seal; independently verified backup before exact
  deletion; absence proof; mandatory stop/host closure; semantic verification and sealing. After
  merge, require fresh separate execution and destructive reset approval naming exact inputs.
- Counts/authority: preparation creates no runtime or sample. D-067 remains 10u 1/3 plus 15u 2/3
  (3/6), and the replacement slot remains null. No backup child, artifact, deletion, restore,
  successor, application, workload, fault or Dataset/headroom inclusion is authorized.

## D-137 - Close guarded reconstruction 003 as incomplete after fractional-delay rounding

- Status: **Executed once with exact D-136 execution/backup and destructive-reset approval on
  2026-10-14; closed invalid/incomplete and immutable.**
- Decision: consume `ob-k8s-clean-reconstruction-003` and classify it as
  `reconstruction_incomplete` with failure `monotonic_wait_nonpositive_delay_before_target`.
  Preserve the ACL-restricted external backup and 20-file sealed artifact without retry, restore,
  evidence edit, helper correction or successor selection.
- Reason: exact merged revision `76dbfe73a04823a30e2bcccd813756a5a1975b7e`, D-135 seal,
  protected ACL, capacity, backup verification, exact delete/absence and clean start all passed.
  During guarded waiting, a remaining positive fractional delay at or below 0.5 ms was rounded to
  integer zero by PowerShell overload selection in `[Math]::Max(0, double)`. The guard correctly
  refused to sample before the target and failed closed, but no complete observation artifact was
  produced and the 36-target acceptance contract was not satisfied.
- Alternatives considered: retry `003`; edit the sealed artifact; treat the error as success;
  restore automatically; patch the helper and continue under the same identity; or select a new
  identity. Each would violate identity/evidence immutability, bypass prospective testing, or
  exceed the approved live scope.
- Expected benefit: the closure preserves a falsifiable distinction between a clean system start
  and successful guarded observation scheduling, and exposes a language-level numeric-overload
  failure that the integer-only fixtures did not cover.
- Trade-offs and limitations: the evidence supports neither reconstruction stability nor
  instability, stale-state repair, unique causality, application readiness or scientific
  validity. It does not determine whether a prospectively corrected floating-point calculation
  would pass all 36 targets. The system was cleanly stopped after the failure.
- Closure evidence: 35 state files and the volume archive SHA-256
  `60e800235e2277eb0b23e5236abb6923dece5b564a14c6a298850ca90b96b174` verified before deletion;
  delete/absence and clean start exit 0 passed; final profile components were Stopped; container
  exit was 130 with OOMKilled false; host WHEA17/Kernel-Power41/BugCheck deltas were 0/0/0.
  Semantic replay passed and the 20-file manifest SHA-256 is
  `37016adf3d435362ea34484666a074c1634811c474fed49030ab91bad6169e1a`.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. No retry, restore, helper correction, successor/new identity, application, workload,
  fault, Dataset/headroom inclusion or further profile deletion is authorized.

## D-138 - Preregister branch-then-ceiling guarded sampling for reconstruction 004

- Status: **User-approved repository preparation on 2026-10-14; runtime, backup creation and
  profile deletion remain unauthorized.**
- Decision: preregister `ob-k8s-clean-reconstruction-004` under gate
  `P2-KUBERNETES-CLEAN-RECONSTRUCTION-004`, with D-137 and its 20-file manifest SHA-256
  `37016adf3d435362ea34484666a074c1634811c474fed49030ab91bad6169e1a` as predecessor.
  Replace the ambiguous numeric-overload delay calculation with branch-then-ceiling: compute the
  remaining time as `double`; return zero only when it is non-positive; otherwise return
  `Ceiling(remaining)` as an integer delay. Retain targets 0, 5, 10, ..., 175 seconds, exactly
  36/36 stable observations, strict start lateness below 5,000 ms and the separate 210-second
  completion bound. Record `guarded_branch_then_ceiling` wait evidence for every observation.
- Reason: D-137 reproduced that `[Math]::Max(0, double)` selects an integer overload in both
  PowerShell 7.6.5 and 5.1, rounding a positive remainder at or below 0.5 ms to zero. An explicit
  positivity branch removes overload selection and ensures every positive fractional remainder
  produces at least a one-millisecond requested wait before the monotonic guard rechecks.
- Alternatives considered: force only the zero literal to `[double]`; clamp to one millisecond
  inside the wait loop; busy-spin; weaken the no-early-start boundary; retry `003`; or restore.
  Explicit-double `Max` works but retains overload-sensitive intent; clamping hides the actual
  sign decision; busy-spin perturbs CPU; relaxing the boundary is retrospective; retry/restore
  violate the D-137 closure or exceed scope.
- Expected benefits: the sign rule is visible and independently testable, sub-millisecond positive
  remainders produce deterministic one-millisecond waits in both supported PowerShell versions,
  and 001–003 historical verifier/seal contracts remain replayable.
- Trade-offs and limitations: Windows sleep may overshoot by scheduler granularity, so lateness
  remains measured and must stay below 5,000 ms. The correction does not guarantee 36 stable
  payloads or completion by 210 seconds, and cannot prove stale-state repair, causality,
  application readiness or scientific validity. Only a separately authorized live run can test
  the operational contract.
- Prospective gates: exact merged revision and clean tree; new absent `004` artifact and external
  backup child; exact runtime root/profile; stopped state and frozen configuration; protected
  D-132 ACL; capacity; D-137 predecessor seal; verified backup before exact delete; absence proof;
  mandatory stop/host closure; semantic verification and sealing. After merge, require fresh
  separate execution and destructive reset approval naming exact inputs.
- Counts/authority: preparation creates no runtime or sample. D-067 remains 10u 1/3 plus 15u 2/3
  (3/6), and the replacement slot remains null. No backup child, artifact, deletion, restore,
  successor, application, workload, fault or Dataset/headroom inclusion is authorized.

## D-139 - Close reconstruction 004 as incomplete after ordered-record summary failure

- Status: **The one separately approved execution at merged revision
  `2157e53ba029a6c10a97d6dd8989aa202d52f341` is closed on 2026-10-14; the identity is consumed.**
- Decision: classify `ob-k8s-clean-reconstruction-004` as `reconstruction_incomplete`. Preserve its
  sensitive external backup and immutable 21-file artifact seal SHA-256
  `a81c23f18d0478908592c902c488ef73f0f5868cad3439f32e8c69adad2628f6`; do not retry, restore,
  patch-and-continue, select a successor or reinterpret the incomplete assessment as success.
- Reason: the protected 35-file state and Docker-volume backup verified before exact profile
  deletion; absence and clean start exit 0 passed; all 36 target observations were Running/
  Configured and began at or after their targets. The post-collection summary then failed because
  `Measure-Object lateness_ms -Maximum` cannot resolve a named property on the in-memory
  `OrderedDictionary` records. The same expression succeeds after JSON conversion to
  `PSCustomObject`, proving a representation-sensitive summary defect rather than a failed status
  observation.
- Independent timing evidence: raw target/start values show minimum actual lateness
  `1.3955 ms`, maximum actual lateness `2079.5337 ms`, and final completion `175973.0922 ms`.
  These values satisfy the preregistered timing limits, but they are diagnostic facts only because
  no successful assessment was produced. All 36 recorded `lateness_ms` values were also rounded to
  whole milliseconds by a residual ambiguous `[Math]::Max(0, double)` overload, so the stored
  derived field is not accepted as exact fractional timing evidence.
- Alternatives considered: relabel from the raw observations; modify and rerun 004; edit the
  sealed artifact; restore the backup; or immediately preregister 005. Relabeling is retrospective,
  reuse/editing violates immutable evidence, restore exceeds authority, and successor selection
  requires a new prospective decision.
- Expected benefits: the operationally healthy observations remain available without overstating
  scientific or verifier success, and both defects are falsifiable from the sealed artifact and
  PowerShell fixtures.
- Trade-offs and limitations: this closure does not establish recoverability success, stale-state
  repair, causality, application readiness or scientific validity. The backup contains sensitive
  runtime credentials and must remain outside the repository under the protected ACL.
- Final safety state: profile components are Stopped; the replacement container is exited/130 with
  OOMKilled false; host WHEA17/Kernel-Power41/BugCheck deltas are 0/0/0. Semantic replay accepts
  only `reconstruction_incomplete`, and offline seal verification passes.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. No retry, helper correction, restore, successor/new identity, application, workload,
  fault, Dataset/headroom inclusion or further profile deletion is authorized.

## D-140 - Preregister representation-safe reconstruction 005

- Status: **User-approved repository-only preparation on 2026-10-14; runtime, backup creation,
  profile deletion and restore remain unauthorized.**
- Decision: preregister `ob-k8s-clean-reconstruction-005` under gate
  `P2-KUBERNETES-CLEAN-RECONSTRUCTION-005`, binding D-139 and the immutable 004 manifest SHA-256
  `a81c23f18d0478908592c902c488ef73f0f5868cad3439f32e8c69adad2628f6`. Preserve each
  observation's fractional lateness as the direct double difference `sample_started - target`.
  Verify that exact value without a clamping overload, explicitly project all stored lateness
  values to a double sequence, and calculate the maximum over that sequence rather than using a
  named-property `Measure-Object` call on ordered records.
- Reason: D-139 identified two independent representation defects after otherwise complete
  collection: named-property aggregation cannot read in-memory `OrderedDictionary` fields, and
  `[Math]::Max(0, double)` selected an integer overload that rounded fractional milliseconds.
  The no-early-start check already rejects negative lateness, so clamping is unnecessary and can
  hide evidence.
- Alternatives considered: convert records through JSON before aggregation; convert every live
  record to `PSCustomObject`; force both `Math.Max` arguments to double; round to a declared
  precision; weaken exact comparison; or retry/relabel 004. JSON and object conversion introduce
  avoidable representation steps, forced `Max` retains unnecessary clamping, rounding/tolerance
  weakens exact evidence, and reusing 004 violates its immutable closure.
- Expected benefits: ordered dictionaries remain usable for deterministic field order, fractional
  milliseconds remain exact at the stored/verified boundary, PowerShell 7 and 5.1 fixtures cover
  the actual representation, and the 001–004 historical semantic and seal replays remain intact.
- Trade-offs and limitations: double values still reflect stopwatch and JSON runtime behavior;
  Windows scheduling can overshoot; and tooling success cannot establish live reconstruction,
  repair, causality, application readiness or scientific validity. A future execution can still
  fail any inherited operational gate.
- Frozen contract: targets 0, 5, 10, ..., 175 seconds; exactly 36/36 stable observations; no start
  before target; lateness strictly below 5,000 ms; completion by 210 seconds. Preserve
  `guarded_branch_then_ceiling`, protected backup/ACL/capacity, exact-profile, absence,
  mandatory-stop, host-health, semantic-verification and seal gates.
- Verification and falsification: run the D-140 preregistration and verifier fixtures in
  PowerShell 7 and Windows PowerShell 5.1; require an ordered-dictionary positive fixture with
  fractional maximum `4999.875`, reject a rounded stored value and the exact `5000` boundary, and
  replay the 001–004 semantic/closure/seal tests without modifying their evidence.
- Counts/authority: preparation creates no backup, artifact, runtime or sample. D-067 remains
  10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains null. No restore, successor,
  application, workload, fault or Dataset/headroom inclusion is authorized. Canonical merge does
  not create live authority; any future execution requires fresh exact approval.

## D-141 - Close reconstruction 005 as incomplete after cross-runtime JSON replay divergence

- Status: **The one separately approved execution at merged revision
  `26daec21ded58a4d01241a0976503351279c1e70` is closed on 2026-10-15; the identity is consumed.**
- Decision: classify `ob-k8s-clean-reconstruction-005` as `reconstruction_incomplete`. Preserve the
  original 22-file evidence and manifest SHA-256
  `f02c370c2a4582b995c47871ac42f8ce696f05cab6ca15ec1bdd1f794f4abaf7` without changing its sealed
  `fresh_kubernetes_reconstruction_supported` assessment. The later canonical closure rejects that
  assessment because the same sealed JSON does not satisfy D-140's exact-lateness semantic replay
  in both required PowerShell runtimes.
- Reason: the authorized PowerShell 7 execution passed protected backup verification, exact
  delete/absence, clean start, 36/36 stable observations, no-early-start, `<5000 ms` lateness,
  210-second completion, mandatory stop, host health, semantic verification and sealing. A
  post-seal Windows PowerShell 5.1 replay nevertheless fails
  `monotonic_schedule_lateness_mismatch` at target indexes 32, 34 and 35. Its JSON conversion reads
  each stored `lateness_ms` one adjacent IEEE-754 double above the value obtained by subtracting
  the parsed start and target; PowerShell 7 reads no mismatch.
- Independent timing evidence: all 36 status payloads are Running/Configured; minimum/maximum raw
  target-start lateness is `2.4809000000004744/34.375200000000405 ms`; final completion is
  `176536.0306 ms`. These are operational diagnostic facts and satisfy the frozen numeric bounds,
  but cannot override the failed cross-runtime exact-replay requirement.
- Alternatives considered: accept the PowerShell 7 result alone; introduce a tolerance or rounded
  representation retrospectively; edit and reseal 005; rerun 005; or immediately select 006.
  Single-runtime acceptance contradicts D-140, retrospective tolerance changes the frozen
  evidence contract, editing/reuse violates immutability, and a successor requires a separate
  prospective research decision.
- Expected benefits: the complete operational evidence remains inspectable while the registry
  does not overstate portable semantic verification. The exact three-record, one-ULP divergence is
  reproducible in both runtimes through a closure test.
- Trade-offs and limitations: this closure does not decide whether a future representation should
  use canonical decimal text, an integer tick/unit, a declared rounding rule or a tolerance. It
  establishes no repair cause, application readiness, scientific validity or recoverability claim.
  The external backup contains sensitive runtime credentials and remains ACL-restricted.
- Final safety state: the profile is Stopped; the container is exited/130 with OOMKilled false;
  host WHEA17/Kernel-Power41/BugCheck deltas are 0/0/0. The original seal and backup verification
  pass. No runner remains active.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains
  null. No retry, evidence edit, helper correction, restore, successor/new identity, application,
  workload, fault, Dataset/headroom inclusion or further profile deletion is authorized.

## D-142 - Select integer Stopwatch ticks and recorded frequency for portable timing evidence

- Status: **User-approved repository-only decision and fixture implementation on 2026-10-15;
  no successor identity or live execution is authorized.**
- Decision: future reconstruction timing evidence must use non-negative
  `System.Diagnostics.Stopwatch.ElapsedTicks` JSON integers plus a positive recorded
  `Stopwatch.Frequency`. The schedule and every observation must carry the same frequency. All
  authoritative integers must be exact `Int64` values within the interoperable JSON safe-integer
  interval `0..9007199254740991`. Human-readable milliseconds are invariant strings and are
  explicitly non-authoritative.
- Exact boundary rules: for sample-start ticks `S`, target milliseconds `T` and frequency `F`,
  calculate `N = S*1000 - T*F` with checked `Int64` products and difference. Require `N >= 0`
  for no early start and `N < 5000*F` for the unchanged strict lateness limit. Require completion
  ticks `C <= 210*F`. A positive remaining delay uses exact ceiling division through
  `Math.DivRem`; PowerShell `/` followed by `[long]` conversion is forbidden because midpoint
  nearest-even conversion can turn a required 1.5-ms ceiling into 2 for the wrong reason and can
  turn other fractional results into non-ceiling values.
- Reason: D-141 proved that decimal JSON produced from the same in-memory `double` timing values
  is not replayed bit-identically by PowerShell 7 and Windows PowerShell 5.1. Raw integer counter
  values preserve the Stopwatch measurement without decimal-to-binary reconstruction, while
  rational integer inequalities directly express the frozen scientific boundaries.
- Alternatives considered: G17 decimal strings, `decimal` strings, IEEE-754 hexadecimal bit
  strings, integer microseconds and a declared tolerance. The string and hexadecimal forms can
  replay but retain floating-point derivation or reduce inspectability; integer microseconds add
  quantization; tolerance can mask corruption and weakens the exact evidence contract. Integer
  ticks plus frequency retain the native counter and permit exact falsification.
- Expected benefits: PowerShell 7 and 5.1 replay the same authoritative integers; early-start,
  strict 5,000-ms lateness and 210-second completion checks require no floating-point equality;
  frequency drift, non-integer JSON values, unsafe integers and arithmetic overflow fail closed.
- Trade-offs and limitations: tick counts are meaningful only with their recorded frequency and
  are less readable than milliseconds. JSON safe-integer restriction is narrower than `Int64`
  but protects consumers that cannot exactly represent larger JSON numbers. The repository helper
  is not wired to the consumed 005 runner; a future identity requires its own prospective decision,
  runner/verifier binding and fresh authorization. Fixture success proves representation
  portability, not reconstruction, repair, causality, application readiness or scientific validity.
- Verification and falsification: `test-d142-tick-representation-contract.ps1` exercises exact
  `Math.DivRem` ceiling, safe-integer/type and overflow gates. The JSON replay fixture exercises 36
  records and rejects early start, exact 5,000-ms lateness, completion after 210 seconds, frequency
  mismatch, floating JSON numerics, unsafe integers and overflowing products. Both fixtures must
  pass in PowerShell 7 and Windows PowerShell 5.1; D-141 and all historical evidence remain
  immutable and independently replayable.
- Counts/authority: no sample, backup, artifact, profile mutation or successor was created. The
  005 identity and its 22-file seal
  `f02c370c2a4582b995c47871ac42f8ce696f05cab6ca15ec1bdd1f794f4abaf7` remain unchanged. D-067
  remains 10u 1/3 plus 15u 2/3 (3/6), and the replacement slot remains null. No runtime, backup,
  delete/reset, restore, application, workload, fault, Dataset/headroom, commit, push or PR
  authority is created.

## D-143 - Preregister tick-based clean reconstruction 006

- Status: **User-approved repository-only successor selection and preparation on 2026-10-15;
  runtime, backup creation, profile deletion/reset and restore remain unauthorized.**
- Decision: select `ob-k8s-clean-reconstruction-006` under
  `P2-KUBERNETES-CLEAN-RECONSTRUCTION-006` as the only prospective reconstruction identity. Bind
  the immutable D-141 005 manifest SHA-256
  `f02c370c2a4582b995c47871ac42f8ce696f05cab6ca15ec1bdd1f794f4abaf7` as predecessor and D-142 as
  the representation decision. Use evidence schema v3 with authoritative JSON-safe `Int64`
  Stopwatch ticks plus repeated matching frequency; keep invariant millisecond strings
  non-authoritative.
- Reason: D-141 consumed 005 because direct-double JSON replay was not invariant across the two
  required PowerShell runtimes. D-142 independently established an exact integer/rational
  representation but intentionally did not select an identity or wire a live runner. A new
  identity is required to preserve 005 immutability while testing the approved representation
  prospectively.
- Frozen contract: retain targets 0, 5, 10, ..., 175 seconds; exactly 36/36 stable observations;
  no early start; lateness strictly below 5,000 ms; completion by 210 seconds; protected backup
  ACL/capacity, exact profile/configuration, verified backup-before-delete, exact absence, clean
  system-only bootstrap, mandatory stop/host closure, semantic verification and sealing. The
  integer rules remain `S*1000 - T*F >= 0`, `S*1000 - T*F < 5000*F`, and `C <= 210*F`.
- Alternatives considered: reuse or relabel 005; retrofit its sealed JSON; use tolerance/G17/hex
  representations; create 006 without binding the D-141 seal; or stop reconstruction work. Reuse
  and retrofit violate immutable evidence, tolerance weakens exactness, other representations
  discard the approved D-142 contract, an unbound successor breaks provenance, and stopping would
  leave clean reconstruction support unresolved despite a tested prospective representation.
- Expected benefits: consumed identities 001–005 are rejected before revision/path/runtime access;
  the runner and verifier share one exact tick contract; schema/version and representation drift
  fail closed; PowerShell 7 and 5.1 fixtures can falsify the same 36-record evidence without
  decimal-to-binary equality.
- Trade-offs and limitations: repository fixture success cannot establish clean reconstruction,
  stale-state repair, causality, application readiness or scientific validity. A future execution
  still creates sensitive backup material and destroys the exact profile, so it requires merged
  code plus fresh exact execution and destructive-reset approval. The identity is selected but no
  artifact or sample exists yet.
- Verification and falsification: require D-143 preregistration and semantic-verifier fixtures in
  PowerShell 7 and Windows PowerShell 5.1; reject consumed 005, wrong predecessor/representation,
  frequency drift, exact 5,000-ms lateness, assessment numerator drift, misleading display text,
  unsafe integer/type/overflow inputs and schema drift. Replay D-140, D-141 and D-142 fixtures
  without modifying historical evidence.
- Counts/authority: repository preparation creates no backup, artifact, runtime or sample. D-067
  remains 10u 1/3 plus 15u 2/3 (3/6); the prospective replacement slot is now
  `ob-k8s-clean-reconstruction-006`. No execution, backup child, profile deletion/reset, restore,
  application, workload, fault or Dataset/headroom inclusion is authorized. Canonical merge will
  not create live authority.

## D-144 - Close reconstruction 006 as supported operational reconstruction

- Status: **The one separately approved execution at merged revision
  `4047524d1c56e975896c5b994d021bf9d00c00fd` completed on 2026-11-02; the identity is consumed.**
- Decision: classify `ob-k8s-clean-reconstruction-006` as
  `fresh_kubernetes_reconstruction_supported`. Preserve its 22-file evidence and manifest SHA-256
  `f92c9e69ffa17079b2dfd7b662beb374bd09a4e9b2d547f4c68419425a363a10` unchanged. Close 006 and
  add it to the early `closed_reconstruction_id` guard; do not restore the preserved predecessor
  state or select a successor.
- Reason: the approved run passed protected ACL/capacity, immutable D-141 predecessor, verified
  backup-before-delete, exact delete/absence, clean system-only start, 36/36 stable tick
  observations, exact D-142 rational timing checks, mandatory stop, host health, semantic replay
  and offline sealing. Independent post-run replay passed for the backup, assessment and seal.
- Independent timing evidence: the repeated `Stopwatch.Frequency` is `10,000,000`; all 36 targets
  started on or after their target. Minimum/maximum lateness is `0.7024/55.1275 ms` and completion
  is `175995.8228 ms`, satisfying no-early, strict `<5000 ms` and `<=210 s` boundaries without
  using display strings for acceptance.
- Alternatives considered: leave 006 merely planned; restore the sensitive backup; rerun 006;
  infer application readiness; or immediately select another identity. These would respectively
  contradict sealed execution evidence, exceed authority, reuse a consumed ID, overstate a
  system-only diagnostic, or make an unapproved successor decision.
- Expected benefits: clean Minikube reconstruction now has portable, independently replayable
  operational support across PowerShell 7 and 5.1 while historical 001-005 evidence remains
  immutable and the runner fails closed against every consumed reconstruction ID.
- Trade-offs and limitations: the result is system-only. It does not establish application or
  workload readiness, scientific validity, repair cause, general recoverability, transport
  equivalence, Dataset eligibility or headroom evidence. The external backup contains sensitive
  runtime credentials and remains ACL-restricted.
- Final safety state: the profile is Stopped; the container is exited/130 with `OOMKilled=false`;
  host WHEA17/Kernel-Power41/BugCheck deltas are `0/0/0`; USB/RNDIS remained the sole IPv4 default
  route. The verified backup remains preserved and no runner remains active.
- Counts/authority: D-067 remains 10u 1/3 plus 15u 2/3 (3/6), and the prospective reconstruction
  replacement slot returns to null. No retry, evidence edit, restore, repair, successor/new
  identity, application, workload, fault, Dataset/headroom inclusion or further profile deletion
  is authorized.

## D-145 - Preregister source-bound USB phone-Wi-Fi successor normal 013

- Status: **User-approved repository preparation on 2026-11-05; live runtime remains separately
  gated.**
- Decision: preregister unique `ob-netdelay-500m-normal-10u-013` at the original randomized D-067
  `10u-002` replacement position. Keep 012 consumed/invalid, preserve `10u-003` as the final slot,
  and retain accepted counts at 10u 1/3 plus 15u 2/3 (3/6). Bind the active 3+4 repository
  identities and effective sequence slot to 013 while leaving `execution_authorized=false`.
- Reason: D-128 closed 012 before warm-up, baseline or telemetry, and D-144 supports only clean
  system reconstruction. A new immutable identity under the unchanged contract is required to
  collect the missing normal without relabeling 012 or treating system readiness as scientific
  evidence.
- Alternatives considered: reuse 012; leave the slot null; change transport; repair or restore
  preserved state before preregistration; or stop normal collection at 3/6. Reuse violates
  immutable provenance, transport change creates a new comparison boundary, and repair/restore
  requires separate operational authority. Deferral or stopping remains scientifically
  permissible but was not selected.
- Frozen contract: inherit D-067/D-115/D-116/D-117/D-118/D-120/D-124/D-126/D-127 without changing
  workload, seed, 500m/100m resources, 100m no-toxic proxy, frozen SLO, durations, complete
  closure, USB/RNDIS isolation, fresh `wifi_only_cellular_disabled` declaration, nonempty
  background-load note, manual/no-retry behavior, pinned physical source or provenance sealing.
- Expected benefit: 013 fails closed before artifacts on closed/foreign identity, transport,
  source, bundle or authorization mismatch. A separately authorized and completely valid sealed
  result may fill the missing 10u slot while preserving direct comparability.
- Trade-offs and limitations: repository tests cannot prove Docker/Minikube readiness, application
  availability, phone uplink truth, transport stability or scientific validity. The 2026-11-05
  phone Wi-Fi/cellular-off statement is operator provenance only and must be declared afresh at
  execution. One valid 013 would advance accepted normals only to 4/6.
- Verification and falsification: pre-D-145 relevant working-tree, Git-history, canonical/config,
  runner/test and headroom-artifact searches must have no 013 match while the 012 positive control
  matches. Require exact 3+4 config identity, D-145 decision-input sequence, closed 002/004..012
  guard, runner/metadata D-145 dispatch, source-bound bundle gates, negative gate-order fixtures
  and unchanged mentor-policy checks without starting infrastructure.
- Scope/authority: repository config, preregistration, deterministic tests and canonical documents
  are authorized. Commit, push, PR/merge, Docker/Minikube start, reset/delete/clean, restore,
  repair, workload, normal runtime, retry, fault, Dataset inclusion and headroom calculation are
  not authorized by this decision. A later live request must name the merged D-145 revision,
  exact runtime-state root, exact physical source root, fresh transport declaration and
  background-load note, and must pass every gate again.

## D-146 - Close invalid/incomplete normal 013 after deployment availability timeout

- Status: **Execution evidence closed on 2026-11-05 after the separately approved single
  D-145 run.**
- Decision: classify `ob-netdelay-500m-normal-10u-013` invalid/incomplete, permanently close
  its ID, exclude it from Dataset, D-067 and headroom inputs, and restore the original effective
  replacement slot to null pending a separate prospective decision.
- Reason: the exact merged revision, 3+4 identity, physical source, D-126 bundle, USB/RNDIS,
  adapter isolation, host-health, Docker, stopped-profile and fresh operator-note gates passed.
  Minikube and source-bound base apply began, but the bounded 15-minute all-deployment Available
  gate timed out for all 15 deployments before warm-up, baseline or telemetry. The rollback apply
  ran, but recommendationservice exceeded its rollback progress deadline. No pod-state evidence
  was produced before failure, so the record does not establish a unique root cause.
- Alternatives considered: retry 013 after Docker/transport readiness was reconfirmed; repair or
  reset the profile; inspect and mutate pods/controllers; count the attempted deployment as a
  normal sample; or select a successor inside this closure. Retry violates immutable provenance,
  intervention changes the preregistered lifecycle, no scientific window exists to count, and a
  successor requires a separate prospective decision.
- Expected benefit: the early closed-ID guard prevents accidental ID reuse, while the seal keeps
  the exact deployment failure, environment covariates and safe stopped state independently
  replayable.
- Trade-offs and limitations: 013 is consumed without a scientific window. The evidence supports
  the observed timeout and rollback failure, but not a unique controller, image, resource,
  transport, background-load or application cause.
- Closure: stop exit was 0; profile components were Stopped; container state was exited/130 with
  OOMKilled=false; host deltas were 0/0/0; USB/RNDIS remained the effective route. Eight original
  files are sealed by manifest SHA-256
  `db1b3ea0df0cde85ad0b7389ab2fc34536d3b68239319cd5629f5abe972d9098`.
- Counts/authority: D-067 remains 10u 1/3 and 15u 2/3 (3/6); effective replacement slot is null.
  No successor, retry, repair, reset/delete, restore, source change, runtime, fault, Dataset
  inclusion or headroom calculation is authorized. The operator's 2026-11-07 readiness statement
  is provenance only and cannot reopen 013.
- Evidence: `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-013-report.md`.

## D-147 - Stop 500m normal collection incomplete at 3/6

- Status: **User-selected prospective stop on 2026-11-08; repository closure only.**
- Decision: stop the D-067 500m normal-baseline collection with 10u `1/3` and 15u `2/3`
  accepted independent runs (`3/6` total). Keep the missing replacement position null, select no
  014 or other successor, and mark the headroom calculation unavailable rather than pending.
- Reason: after D-146 closed 013 before any scientific window, the user explicitly chose not to
  spend further runs or diagnostic work on this baseline milestone. The reported exhaustion of
  the interactive agent token budget explains why the surrounding assistance was interrupted; it
  is not Kubernetes evidence and is not recorded as the technical cause of the deployment timeout.
- Alternatives considered: prepare a bounded preserved-state lifecycle diagnostic; preregister a
  new immutable 014 under the unchanged contract; or leave collection indefinitely pending. The
  diagnostic could improve operational understanding but cannot add a normal sample; 014 could
  fill only one missing slot and still leave the set incomplete; indefinite pending obscures the
  user's actual stop decision.
- Expected benefits: the project no longer implies that a successor is owed or that headroom is
  merely awaiting execution. It preserves every accepted and invalid run unchanged while making
  the negative boundary independently visible to tools and readers.
- Trade-offs and limitations: no quantitative 500m normal upper bound, measurement margin or
  network-delay feasibility/headroom result can be produced from the incomplete workload-separated
  sets. The delay ladder, manifestation screen, confirmatory incidents and fault execution remain
  unopened. This is a scope stop, not evidence that the fault is infeasible and not a root-cause
  finding for 013.
- Verification and falsification: require the decision-input profile to contain D-147 exactly once,
  retain the effective sequence with a null fourth position, preserve invalid 013 and counts 1/3
  plus 2/3, expose `collection_stopped_incomplete_no_replacement` and
  `unavailable_collection_stopped_at_3_of_6`, keep execution authorization false, and reject any
  014 identity or claim that headroom was calculated.
- Scope/authority: this decision authorizes repository-only closure records and deterministic
  tests. It authorizes no runtime, diagnostic, successor, retry, repair, reset/delete, restore,
  source/config deployment change, fault, Dataset relabeling, headroom calculation, commit, push or
  PR. Reopening collection would require a new explicit research decision and fresh authority; it
  must not reinterpret D-147 or reuse a consumed ID.

## D-148 - Course-bounded reproducible publication and venue-access strategy

- Status: **User-approved prospective publication-scope decision on 2026-11-08; repository and
  offline-analysis work only.**
- Decision: produce a submission-ready academic package within a preferred `6-8 week` window and
  an absolute `3 month` course boundary. The package will be an English methods plus bounded
  negative-result/feasibility paper, an independently exercisable reproducibility artifact, a
  Turkish course summary and a defense presentation. It will use existing immutable evidence;
  it will not wait for or claim the D-064 60-positive/60-control confirmatory result.
- Claim boundary: the current publishable candidate is that the tested CPU-stress profiles showed
  repeatable physical actuation across two workloads and three severities while the 15 valid fault
  runs produced `0/15` frozen-SLO manifestations, and that fail-closed validity gates kept 14
  invalid attempts out of scientific interpretation. This is a bounded result for the tested
  profiles and host, not a universal CPU-stress conclusion. D-147 remains an incomplete 3/6 scope
  stop and must not be reported as network-delay infeasibility or as a negative treatment effect.
- Week-1 frozen research questions (`2026-11-09`):
  1. **RQ1 — physical actuation:** Under the recorded project host and the versioned 10-user and
     15-user workload profiles, did the tested low/medium/high CPU-stress profiles produce
     descriptively repeatable recommendationservice CPU actuation?
  2. **RQ2 — frozen-SLO outcome:** Across the 15 valid CPU-fault runs, did the prospectively frozen
     `p1-cpu-001-slo-v1` contract produce a failure manifestation or any positive lead-time event?
  3. **RQ3 — evidence governance:** Did the fail-closed provenance and validity chain preserve an
     independently auditable separation of 21 valid runs and 14 invalid attempts across all 35
     P1-CPU-001 attempts?

  These questions are descriptive feasibility and evidence-governance questions. They do not ask
  whether CPU stress is universally ineffective, whether a predictive model is accurate, or
  whether network delay is feasible. Workload, severity, target service, host, SLO and validity
  boundaries may not be generalized beyond their versioned evidence.
- Week-1 frozen claim-evidence matrix (`2026-11-09`):

  | ID and admissible wording | Exact evidence/report source | Independent verifier or replay route | Falsification or rejection condition |
  |---|---|---|---|
  | C148-01 — The evaluated population is the recorded project host, `ob-default-10u-1r-v1` and `ob-second-15u-1r-v1`, recommendationservice, and the versioned low/medium/high CPU profiles only. | `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`; the 15 valid fault-run report rows in `results_registry.md`; per-run `p0-env/artifacts/P1-CPU-001/ob-cpu-*-report.md` files. | Cross-check every accepted registry row against its run report, scientific metadata and final receipt with `p0-env/scripts/verify-finalized-run.ps1`. | Reject or narrow the claim if any accepted row has a different workload, target, severity/profile, host provenance or receipt identity. No other host or deployment is covered. |
  | C148-02 — Physical actuation repeated descriptively across both tested workloads and all three tested severities. For 10u, mean CPU increases were `50.349/99.649/146.941m` with CV `3.576%/4.947%/2.254%`; for 15u they were `51.098/93.987/140.435m` with CV `5.384%/0.704%/5.312%`. | `p0-env/artifacts/P1-CPU-LOW-REPEAT-001/report.md`; `p0-env/artifacts/P1-CPU-MEDIUM-REPEAT-001/report.md`; `p0-env/artifacts/P1-CPU-HIGH-REPEAT-001/report.md`; `p0-env/artifacts/P1-SECOND-WORKLOAD-FAULT-BLOCK-001/report.md`; consolidated by `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`. | Recompute each run's fault-minus-baseline CPU delta with `p0-env/scripts/analyze-cpu-fault-effect.py`, exercise its contract with `p0-env/scripts/test-cpu-fault-effect.py`, and verify each accepted final receipt with `p0-env/scripts/verify-finalized-run.ps1`. | Reject the repeatability wording if accepted-run membership differs, a physical-effect gate fails, recomputed means/CVs differ, or any severity/workload cell lacks its recorded valid repeats. This is not treatment efficacy or external validity. |
  | C148-03 — The 15 valid CPU-fault runs produced `0/15` manifestations under frozen `p1-cpu-001-slo-v1`; therefore observed positive manifestation events and positive lead-time examples were both zero. | `p0-env/config/slo/p1-cpu-001-slo-v1.json`; every accepted run's `manifestation-evidence.json` and scientific metadata/final receipt; `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`; `dataset_card.md` section 11. | Replay manifestation with `p0-env/scripts/detect-fault-manifestation.py`, test the detector with `p0-env/scripts/test-fault-manifestation.py`, and verify accepted receipts with `p0-env/scripts/verify-finalized-run.ps1`. | Reject `0/15` if any of the same 15 valid runs has a non-null frozen-SLO manifestation or if replay/profile hashes do not match. An event in an invalid or normal run cannot falsify or support the valid fault result. |
  | C148-04 — P1-CPU-001 contains 35 attempts: 21 registry-valid runs (`6` normal, `15` fault) and 14 invalid attempts. Invalid attempts remain visible but are excluded from scientific effect and manifestation denominators. | Status rows under P1-CPU-001 in `results_registry.md`; run accounting in `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`; `dataset_card.md` section 11. | Count registry rows by status and class with `p0-env/scripts/audit-d148-cpu-publication-evidence.ps1`; inspect every run's unique tracked report without relabeling it. Final-receipt replay readiness is reported separately under C148-05. | Reject the accounting if the registry does not yield exactly 21 valid plus 14 invalid, if any of the 35 report identities is absent/mismatched, if an invalid attempt enters an effect denominator, or if an ID is reused. `21/35 = 60%` is validity accounting, not a treatment success rate. |
  | C148-05 — Historical closure and per-run reports record that the 21 registry-valid CPU runs passed archive/provenance and final-receipt replay gates, but independent replay from the current D-148 worktree is **not yet established** because its CPU `finalized/<run-id>/receipt.json` and `sha256-manifest.json` bundles are absent. Feature-window missingness is also not established. | `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`; `dataset_card.md` sections 9 and 11; per-run reports; Week-2 audit below. | Run `p0-env/scripts/audit-d148-cpu-publication-evidence.ps1 -RequireReceiptReplay`, followed by `p0-env/scripts/verify-finalized-run.ps1` for every accepted receipt, only after an authorized, source-bound receipt bundle is available. The current command must fail closed. | C148-05 is not manuscript-ready while receipt replay readiness is false. After a bundle is supplied, narrow or reject archive coverage if any receipt/hash chain fails; never infer feature completeness without a canonical feature-window/missingness audit. |
  | C148-06 — No event-level rule/logistic/XGBoost, LLM or GAT performance claim is scientifically defined by this evidence because there are zero positive manifestation/lead-time events and no frozen feature-window dataset. | `p0-env/artifacts/P1-CPU-001-CLOSURE-001/report.md`; `dataset_card.md` sections 5, 9 and 11; `results_registry.md` pilot decision table. | Confirm C148-03 and the absence of a canonical feature-window/missingness artifact; inspect the closure decision table rather than running a model. | This limitation changes only if separately governed evidence supplies valid positive events and a frozen feature dataset. Model output alone cannot falsify the present evidence boundary. |
  | C148-07 — D-147 is an incomplete 500m normal-baseline scope stop at 10u `1/3` plus 15u `2/3` (`3/6`), with replacement null and headroom unavailable. It is neither network-delay infeasibility nor a treatment-effect result. | D-147 in this log; `p0-env/config/analysis/network-delay-headroom-decision-inputs-v1.json`; `p0-env/artifacts/P2-NETWORK-DELAY-HEADROOM-001/ob-netdelay-500m-normal-10u-013-report.md`. | Run `p0-env/scripts/verify-network-delay-headroom-decision-inputs.py` and require `collection_stopped_incomplete_no_replacement`, `unavailable_collection_stopped_at_3_of_6`, no 014 and `execution_authorized=false`. | Reject any network-delay result wording if the required six workload-separated normals, sealed headroom and treatment runs do not exist. A future reopening cannot retroactively turn D-147 into a result. |
  | C148-08 — The course paper does not complete or reduce D-064: future confirmatory evaluation still targets 60 independent positive incidents plus 60 independent normal controls, and windows within a run are not independent samples. | D-064 in this log; `experiment_protocol.md` sections 1 and 3; `dataset_card.md` collection target; D-148 scope above. | Recompute the recorded McNemar approximation `n=56.514`, rounded to 57 and operationally 60, and audit that no course-paper count substitutes windows or pilot runs for independent incidents/controls. | Reject any confirmatory, powered model-comparison or false-alarm-estimation claim until the prospectively governed 60-positive/60-control evidence exists. Changing the target requires a new research decision. |

  C148-01 through C148-04 may be drafted as bounded empirical/method results after their tracked
  evidence audit passes. C148-05 is held from manuscript-ready status until independent receipt
  replay passes. C148-06 through C148-08 are mandatory limitation and exclusion boundaries. A
  failed audit narrows the affected claim rather than relabeling evidence.
- Week-2 read-only evidence audit (`2026-11-09`):
  - `p0-env/scripts/audit-d148-cpu-publication-evidence.ps1` derives its result from
    `results_registry.md` and the current Git `HEAD`; it writes no evidence or audit output file.
  - Taxonomy passed: `35` unique attempts = `21` registry-valid (`6` normal + `15` fault) and `14`
    invalid (`2` normal + `12` fault). All `35/35` unique run reports are tracked and contain their
    recorded run identity.
  - The 14 invalid attempts remain unchanged. For audit explanation only, they separate into two
    invalid normal baselines (`ob-cpu-normal-001`, `ob-cpu-15u-normal-002`), five attempts that
    stopped before fault actuation (`ob-cpu-low-001`, `ob-cpu-low-007`,
    `ob-cpu-15u-medium-002`, `ob-cpu-15u-low-002`, `ob-cpu-15u-low-003`) and seven attempts that
    observed later lifecycle/effect/finalization failures (`ob-cpu-low-002`, `ob-cpu-low-003`,
    `ob-cpu-low-006`, `ob-cpu-low-008`, `ob-cpu-medium-002`, `ob-cpu-15u-medium-003`,
    `ob-cpu-15u-medium-001`). These are descriptive audit groupings, not new labels.
  - Tracked fault evidence passed for all `15/15` valid fault runs: draft metadata, injector
    evidence/execution, run assessment and manifestation evidence are present; run IDs agree;
    physical-effect, pod and host gates pass; all use `p1-cpu-001-slo-v1`; and all manifestation
    results are null. Direct recomputation reproduced the six frozen cells: 10u low/medium/high
    mean increases `50.349/99.649/146.941m` with CV `3.576%/4.947%/2.254%`, and 15u
    low/medium/high `51.098/93.987/140.435m` with CV `5.384%/0.704%/5.312%`.
  - Receipt/seal replay is fail-closed incomplete: this worktree and its current Git tree contain
    no CPU `p0-env/artifacts/finalized/<run-id>/receipt.json` plus `sha256-manifest.json` pairs for
    the 21 registry-valid CPU runs. Therefore the historical reports' receipt-pass statements are
    preserved as provenance, but cannot yet be promoted to an independently replayed D-148
    artifact claim. Locating, copying or restoring any receipt bundle requires separate explicit
    user authority and source/hash verification; this audit performs none of those actions.
- Week-3 deterministic publication candidates (`2026-11-09`):
  - `p0-env/scripts/generate-d148-week3-publication-candidates.py` reads only the canonical
    `HEAD:results_registry.md` P1-CPU-001 rows and the 15 valid-fault tracked Git JSON contracts. It
    uses Python's standard library, requires an empty output directory, and performs no runtime,
    receipt search, evidence mutation or label change.
  - The derived package lives at `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-03/` because it
    is a versioned D-148 milestone artifact, not canonical raw evidence. It contains candidate
    run-accounting and six-cell physical-effect tables in CSV/Markdown, a 15-run supplement, one
    SVG figure, metadata, README and a nine-payload SHA-256 manifest.
  - Two independent temporary generations produced byte-identical sets of ten files; the final
    manifest verified all nine payloads and its own SHA-256 is
    `cad89a01886168ce1da9fe411eeddfe8e80ec2da2e59ed9ce76b4e464e3f32d1`. Visual QA confirmed that
    axes, legend, cell `n`, sample-SD bars and limitation notes are readable without clipping.
  - The outputs reproduce `35 = 21 valid + 14 invalid`, the six frozen mean/CV cells and `0/15`
    manifestation. Figure error bars are sample standard deviations, not confidence intervals;
    the outputs are descriptive same-host candidates, not inferential estimates.
  - Metadata keeps C148-01 through C148-04 at `tracked_evidence_audit_passed`, C148-05 at
    `held_receipt_replay_incomplete`, receipt readiness `0/21` and runtime false. The package is
    therefore suitable for Week-4 drafting only with these visible boundaries and cannot be called
    a complete independently replayable artifact.
- Week-4 bounded manuscript sections (`2026-11-09`):
  - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-04/manuscript-sections.md` drafts English
    Methods, Results and six Threats-to-Validity subsections from C148-01 through C148-04 only. It
    reports `35 = 21 valid + 14 invalid`, the six frozen descriptive cells and `0/15` manifestation;
    sample SD is explicitly not a confidence interval and no model or inferential result is claimed.
  - `claim-traceability.md` maps C148-01 through C148-08 to their evidence and falsification/hold
    conditions. C148-05 remains held at receipt readiness `0/21`; C148-06 through C148-08 remain
    mandatory limitations, including the same-host boundary, the future D-064 `60 + 60` target and
    D-147's incomplete `3/6` workflow status.
  - `p0-env/scripts/verify-d148-week4-manuscript.py` recomputes the run accounting and six numerical
    cells from the Week-3 CSV payloads, checks all 15 fault rows remain null-manifestation, verifies
    metadata/traceability boundaries and rejects selected overclaims. It passed without runtime.
  - The four Week-4 document payloads passed their SHA-256 manifest. The manifest's own SHA-256 is
    `a4b66055da53a3213be2a538c7b1c332209dc41384b5ee6db3b532ea0341cde2`. The package remains
    `not_submission_ready` and authorizes no receipt retrieval, experiment, upload or publication.
- Week-5 related work and contribution comparison (`2026-11-09`):
  - Five locally held publications were inspected at the PDF level and bound by DOI and SHA-256 in
    `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-05/source-ledger.json`: MULAN, GALR,
    *Between Promise and Pain*, the proactive-SLO mini-review and the ACM LLM4AIOps survey. The
    last source supplies broad taxonomy only; it is not treated as a directly comparable experiment.
  - The comparison separates task timing and evaluation units. MULAN is multimodal reactive RCA;
    GALR is post-event LLM/GAT localization plus offline recovery planning; the APSys study exposes
    tool-augmented LLM-agent failure modes; the SLO review defines precision-constrained earliness,
    coverage and false-alarm requirements. D-148 neither reproduces nor outperforms these systems.
  - Three admissible contributions are frozen for the course draft: W5-C01 distinguishes physical
    fault actuation from frozen-SLO manifestation; W5-C02 shows how fail-closed validity accounting
    changes the evidential denominator while preserving all attempts; W5-C03 reports tracked and
    receipt-level reproducibility as separate layers. These are bounded method/negative-result
    contributions, not model, causal-effect, external-validity or first-of-kind architecture claims.
  - `p0-env/scripts/verify-d148-week5-related-work.py` passed DOI identity, required-boundary and
    prohibited-overclaim checks. With `--source-root`, all five inspected PDF hashes also passed.
    The five Week-5 payloads passed their manifest; its own SHA-256 is
    `fac79bfcde003968a09b429697bf1a42cfe0a0bf99375cf7b08c504305ee03a0`.
  - C148-05 remains held at `0/21`, D-064 remains future `60 + 60`, and D-147 remains an incomplete
    `3/6` workflow stop. Week 5 is `not_submission_ready` and grants no runtime, model training,
    receipt retrieval, external upload, submission, commit, push or publication authority.
- Week-6 artifact inventory, replay guide and portability correction (`2026-11-09`):
  - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-06/` inventories canonical sources, the
    frozen SLO/workload/fault contracts, 35 reports, 15 valid-fault tracked contracts, derived
    Weeks 3-5 packages, verification tools, five optional PDF sources and the unavailable receipt
    layer. Git, Python standard library and PowerShell are sufficient; runtime services are not.
  - Merge-boundary audit found that the initial Week-3 manifest had been computed over Windows
    worktree bytes before Git normalization: six of nine text payload hashes differed from their
    committed LF Git blobs while every scientific table value, membership and figure content was
    unchanged. The historical manifest self-hash
    `cad89a01886168ce1da9fe411eeddfe8e80ec2da2e59ed9ce76b4e464e3f32d1` is preserved as a
    pre-commit worktree result and must not be used as committed-blob integrity evidence.
  - The Week-3 generator now accepts `--source-revision`, resolves it to a commit, reads registry
    and tracked JSON from that revision, writes generated text with explicit LF endings and states
    that exact comparison targets Git blob bytes. Regeneration remains fail-closed on a non-empty
    output directory. The package was regenerated from pinned source
    `0ecb6011189c0a47b46019ec1d626ae7043e19e0`; scientific outputs remain unchanged. Its corrected
    manifest self-hash is `e431cc598230ef45928d41cfd6d590f7c2b80792fa2f453e38e926dde73ec415`,
    which supersedes the old hash only for artifact-portability and integrity purposes.
  - `p0-env/scripts/verify-d148-week6-artifact-package.py --worktree --full-replay` passed the
    inventory, Weeks 3-6 manifests, exact pinned Week-3 regeneration, Week-2 tracked audit, Week-4
    manuscript verifier, Week-5 verifier and five optional PDF hashes. The strict receipt route
    failed as required with `d148_cpu_receipt_replay_not_ready`. The five-payload Week-6 manifest
    has SHA-256 `c64b31dcdc1706cd88ec366c424e7966d900f9fda23fa8ca6416f6e056da62fb`.
  - Receipt replay remains `0/21` and C148-05 remains held. This correction changes no experiment
    validity, label, denominator, threshold, manifestation result or research conclusion; it grants
    no receipt search/recovery, runtime, model training, upload, submission, commit or push authority.
- Week-7 ACM-style manuscript and anonymized-supplement candidates (`2026-11-09`):
  - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-07/manuscript-draft.md` integrates the verified
    Weeks 3-6 material into an English ACM-style Markdown structure with abstract, three research
    questions, related work, study design, results, artifact design, discussion, validity threats,
    ethics and conclusion. It is a reviewable content draft, not yet `acmart` LaTeX or a rendered PDF.
  - The draft reports exactly `35` attempts = `21` valid + `14` invalid, the six frozen descriptive
    CPU cells, `0/15` manifestation, and `0/21` receipt pairs. W5-C01 through W5-C03 are the only
    positive contribution claims; D-064's future `60` positive + `60` normal target and all same-host,
    no-model, no-causal and no-external-validity boundaries remain explicit.
  - `anonymized-supplement.md` separates tracked evidence, derived publication data, claim audits and
    replay checks. It is an anonymized-text candidate only: Git history and the eventual export archive
    still require a separate double-blind review, and run/configuration identifiers must be checked for
    accidental deanonymization before export.
  - `p0-env/scripts/verify-d148-week7-draft.py` passed required-section, exact-number, citation, metadata,
    manifest, selected anonymity-leak and prohibited-overclaim checks. The five-payload Week-7 manifest
    has SHA-256 `8e8048da6f18d606db5b6b67d0e869b46ee2998c82400689f5fb549ac3204db3`.
    Passing establishes manuscript consistency with the tracked package only; receipt replay remains
    unavailable and no runtime, model, upload, submission, commit, push or publication authority is granted.
- Week-8 adviser-review delivery candidates (`2026-11-09`):
  - Week 8 encountered a binding status conflict: the schedule requested a submission-ready PDF, while
    C148-05 remains held because receipt replay is `0/21`. The deliverables are therefore explicitly
    labeled anonymous adviser-review or submission-layout candidates, not submission-ready artifacts.
  - A four-page Letter, two-column manuscript PDF was generated from the verified Week-7 text. Its
    metadata names only `Anonymous Author(s)`, its SHA-256 is
    `3e93d0bbb0e7e9d03dd36deb95946e5275e12b0f21666fb4f4956a597e389810`, and all four rendered pages
    passed visual inspection for clipping, overlap, hierarchy, table and figure legibility.
  - An editable eight-slide Turkish defense presentation was generated with two native PowerPoint charts.
    Package integrity, first-party reimport, slide geometry, Arial font policy and native-chart ownership
    passed; all slides passed rendered visual review. Its SHA-256 is
    `b43e69d1b2d4916979036abf207fd5c5e4314c4eac558bd0708b7687583ab1ec`.
  - The Turkish summary preserves `35/21/14`, the six descriptive means, `0/15`, `0/21`, future `60 + 60`
    and the distinction between supported and forbidden claims. A deterministic 24-entry history-free
    archive candidate excludes canonical governance, raw tracked evidence and absent receipts; two builds
    matched at SHA-256 `1578da7a4508db22e7b36d21e958bbb7f9ed3f20438892c71b319bd225d51ee3`.
  - `p0-env/scripts/verify-d148-week8-deliverables.py` passed PDF/PPTX structure, exact evidence text,
    metadata, direct-identifier scanning, archive checksums and Week-7 dependency verification. The
    six-payload Week-8 manifest SHA-256 is
    `92a89d9438a17bd09507e1c2dcc862875a2c34c1269af18e69ba5cc72f09f0a7`.
    Native PowerPoint opening, adviser acceptance, venue adaptation and final double-blind review remain
    unverified. No runtime, receipt recovery, model, upload, submission, commit, push or publication
    authority is granted.
- Reason: the user is a student who needs a demonstrable academic output to complete a course.
  Extending the course milestone to the full confirmatory collection would exceed the available
  time and would encourage unsupported model claims. A rigorous negative-result/methods paper can
  instead make the preserved invalid-run accounting, immutable evidence and replayable verifier
  chain independently useful without weakening any scientific gate.
- Authorship and cost context: the student expects to submit with associate-professor/professor
  advisers. The university may cover a relative share of paper, registration or publication fees,
  but travel and accommodation can remain material. Venue selection therefore evaluates remote
  **author presentation**, not merely remote attendance, alongside scientific fit, review quality,
  archival publication, deadline, registration/APC exposure and adviser availability.
- Venue decision rule: no venue is final until its official current call confirms scope, deadline,
  publication route, author-presentation mode and costs, and the advisers approve submission.
  Pages checked on `2026-11-08` are time-sensitive and must be reverified before submission or
  payment:

  | Venue/status | Scientific and publication fit | Presentation/cost finding | Current decision |
  |---|---|---|---|
  | [EASE 2027 RENE](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results) | Strongest current fit: rigorous negative/null results, reproducibility barriers and actionable methodological insight; 10-page ACM paper; abstract `2027-02-22`, paper `2027-03-01`. EASE describes the series as CORE A. | At least one author must register and present; the official RENE page does not promise remote author presentation. | Primary scientific target only if an adviser can attend or organizers later confirm remote presentation in writing. |
  | [IEEE IRAI 2027](https://irai2027.ieee-ies.org/for_authors/index.html) | IEEE IES, 6-page regular/4-page WIP, accepted and presented papers submitted to IEEE Xplore; scope fit is conditional on a genuine responsible/predictive-AI or verification contribution. Submission `2027-06-30`, after the course window. | Explicit online presenter workflow: recorded talk plus live online Q&A. | Travel-safe later-stage candidate, not the course-deadline primary target. |
  | [ACM TRUST 2027](https://eigtrust.acm.org/trust2027) | Reproducibility, stress testing and system-level validation are in scope; ACM publication and APC exposure apply. | Explicit full virtual participation for authors. | Rejected for this cycle: the `2026-11-15` paper deadline is incompatible with the approved 6-8 week quality plan. |
  | [A2NetOps 2027](https://a2netops.github.io/) | Topically adjacent to AIOps, governed evidence and reproducible protocols, but non-archival at AAAI and deadline `2026-11-20`. | Remote attendance exists, but all author presentations must be in person. | Rejected as a course publication target. It demonstrates why attendance and presentation must be checked separately. |
  | [IEEE SCEECS 2027](https://sceecs-info.ieeenitb.com/callforpaper) | Broad IEEE engineering venue; accepted and presented papers are described as submitted to IEEE Xplore. Scientific fit is weaker than EASE and the rendered official schedule did not expose a clear manuscript deadline at review time. | Explicit hybrid physical/virtual presentation. | Unselected contingency only; require adviser review of fit, indexing history, exact deadline and fees before any use. |

- Alternatives considered: pursue the full 60/60 confirmatory program within the course period;
  start a new fault class; train LLM/GAT models without positive lead-time evidence; select any
  hybrid venue regardless of scientific fit; or require the student personally to travel. These
  were rejected respectively for schedule infeasibility, unauthorized scope expansion,
  unsupported evaluation, reputational risk and avoidable cost. A no-travel journal submission
  remains a fallback if conference presentation constraints cannot be satisfied, but no journal
  is selected by this decision.
- Expected benefits: a falsifiable course deliverable can be completed without inventing positive
  incidents or weakening sample-size rules; adviser co-authorship and university fee support can
  be planned early; venue selection becomes auditable; and the artifact can later support a larger
  confirmatory study.
- Trade-offs and limitations: submission readiness or submission evidence within three months is
  controllable, but peer-review acceptance is not. A bounded negative result must not be presented
  as a powered universal null result. Remote presentation policies, fees, indexing and deadlines
  can change. Public DOI deposit, preprint publication, venue submission, registration and payment
  each require separate user/adviser approval and policy revalidation.
- Verification and falsification: every paper claim must map to a sealed artifact or deterministic
  replay; tables and figures must be regenerated offline; invalid attempts must remain visible;
  the paper must state `0/15`, the host/profile boundary, D-147 3/6 incompleteness and the absence
  of confirmatory/model evidence. A venue is rejected if its official current terms contradict the
  recorded presentation, publication, deadline or cost assumptions.
- Scope/authority: this decision authorizes canonical documentation, read-only evidence audit,
  offline analysis tooling and local manuscript/artifact preparation. It authorizes no runtime,
  diagnostic, successor, retry, repair, reset/delete, restore, fault, Dataset relabeling, headroom
  calculation, external upload, DOI publication, submission, registration, payment, commit, push
  or PR.

### Week-9 audience hardening (`2026-11-10`)

- Decision: target academic advisers and software-reliability or empirical-systems reviewers first,
  with a course or internship defense jury as the secondary audience. This changes presentation,
  not the scientific population or claims.
- W9-G01 through W9-G09 were recorded and resolved. The revised four-page PDF now exposes the
  200 mCPU limit, requested +50/+100/+150 mCPU demand, 120 s ramp, 300 s steady phase,
  300/300/120/300/300 lifecycle, workload mix, physical-effect gates, frozen SLO, invalid-attempt
  grouping and all six observed ranges.
- The ten-slide Turkish deck preserves two native charts and adds one native technical-contract
  table. All four PDF pages and ten slides passed rendered visual review; native PowerPoint opening
  remains unverified.
- The deterministic review archive rebuilt byte-identically at SHA-256
  `fc6423d470342fdbc49fd05cd37a9f049884872d77e1f891e57a13f889ce6be7`; the Week-9 verifier passed
  canonical contract, PDF/PPTX structure, native object, metadata, manifest, archive checksum and
  selected identity-leak checks.
- Alternatives considered: retain the compact Week-8 drafts, expand to venue-specific formatting,
  or add new experimental/model claims. The first left review gaps; the latter two require evidence,
  adviser choices or authority not available in Week 9. A venue-neutral technical revision best fits
  the current milestone.
- Trade-offs and limitations: greater technical density improves auditability but is not adviser
  acceptance or venue compliance. Status remains `not_submission_ready`; receipt replay is `0/21`.
  There is no model, runtime, final double-blind approval, upload or submission. Week 9 grants no
  runtime, receipt recovery, publication, commit, push or PR authority.

### Week-10 repository release boundary (`2026-11-10`)

- Decision: the verified Weeks 3-10 repository package may be committed, pushed and proposed in a
  pull request under the user's explicit Week-10 instruction. This repository-delivery status does
  not change the paper's `not_submission_ready` scientific status.
- `release-boundary-review.md` separates scientific accounting, physical actuation, predictive-model
  eligibility, receipt replay, document integrity, native application behavior, anonymity/venue fit,
  repository delivery and merge authority. The Week-10 verifier chains Week 9, checks the unchanged
  PDF/PPTX/ZIP hashes, rebuilds the archive byte-identically, verifies the four-payload manifest and
  confirms the literature source exists in the pinned Git tree.
- The Week-10 manifest SHA-256 is
  `96f5687490e7c188f89c9a3ffa25ef29beb7b1b83cbf1c1e594db7110da69a23`.
  The user-facing PDF, PPTX, ZIP and Turkish guide were copied to
  `C:\Users\Asus-PC\Desktop\D148-Week10-Teslimler`; the three binary hashes match the repository
  sources exactly. This Desktop copy is a convenience surface, not canonical evidence.
- Alternatives considered: mark the polished documents submission-ready, perform venue adaptation,
  or merge immediately. These were rejected because receipt replay, adviser acceptance, native
  PowerPoint behavior, final double-blind review and venue-specific requirements remain unresolved,
  and current authority covers a PR but not merge.
- Scope/authority: Week 10 authorizes repository commit, push and PR only. It authorizes no runtime,
  receipt recovery, model training, evidence relabeling, venue upload, submission, publication,
  registration, payment or merge.
## D-149 - Prospective Ethernet-only transport policy

- Date: `2026-11-26`
- Decision: Ethernet is the only active network transport for every new project runtime,
  diagnostic, preregistration or successor. New work must not select USB tethering,
  `usb_tether_wifi`, phone Wi-Fi/hotspot, mobile-data fallback or host Wi-Fi. Existing transport
  classifiers and historical validators may continue to recognize those values only to replay
  immutable evidence from consumed IDs.
- Reason: the operator now has stable Ethernet access and explicitly retired tethering for future
  work. A single wired transport removes phone-uplink declarations and tether adapter-isolation
  dependencies from new preparation while keeping the active path consistent with the host's
  existing Ethernet qualification boundary.
- Alternatives considered: retain tethering as a fallback; allow Ethernet and tethering in the
  same future collection; or reinterpret historical tether runs as Ethernet-equivalent. These were
  rejected because they reintroduce operator-only uplink evidence, increase transport heterogeneity
  and would blur a material environment change.
- Trade-offs: Ethernet dependence reduces location flexibility. Ethernet availability proves only
  transport readiness; it does not prove application readiness, scientific validity or runtime
  authority. If a future study compares new Ethernet observations with historical tethering data,
  it requires a new prospective decision and fresh Ethernet normal baselines rather than post-hoc
  pooling or relabeling.
- Historical boundary: D-115 through D-145 USB/phone-Wi-Fi records, consumed identities, invalid
  outcomes and seals remain unchanged. D-147 remains stopped incomplete at `3/6`, with replacement
  null and headroom unavailable. D-149 does not create 014, reopen collection or authorize a
  successor, diagnostic, repair, reset/delete, restore, workload, fault or model action.
- Verification/falsification: `p0-env/scripts/verify-mentor-feedback-policy.ps1` must find the
  D-149 Ethernet-only boundary in every canonical operational source. The policy fails if a new
  plan selects a non-Ethernet transport, if historical tethering evidence is relabeled, or if
  Ethernet availability is used as runtime or D-147 reopening authority.
- Expected benefit: future preparation has one independently checkable transport contract while
  historical provenance remains reproducible and scientifically separated.

### D-148 post-merge text-byte portability correction (`2026-11-26`)

- A fresh Windows checkout after PR #172 exposed that the Week 7-10 manifest verifiers compared
  raw worktree text bytes with LF-sealed manifest bytes. Git's CRLF materialization therefore
  produced a false byte-count failure even though the Git blob and scientific content were intact.
- The Week 7-10 verifiers now normalize CRLF to LF only for declared text payload suffixes before
  manifest byte-count and SHA-256 comparison. Binary PDF, PPTX and ZIP bytes remain exact and
  unnormalized.
- The Week 8 and Week 9 archive builders apply an explicit portable text boundary. The Week 8
  builder preserves the two legacy Week 4/5 verifier members as deterministic CRLF because those
  bytes are already part of the sealed archive. A fresh rebuild reproduced the unchanged Week 8
  archive SHA-256 `1578da7a4508db22e7b36d21e958bbb7f9ed3f20438892c71b319bd225d51ee3`;
  the Week 10 verifier then passed.
- This is an integrity-verifier correction only. It changes no experiment evidence, run status,
  count, threshold, manifestation, receipt availability, paper claim or authority boundary.

## D-150 - Operator-reported adviser acceptance and native presentation verification

- Date: `2026-11-26`
- Decision: record the operator's report that the adviser accepts the current venue-neutral D-148
  review package. This closes the adviser-acceptance gate for the reviewed package only. No
  independently archived written adviser message was supplied, so the record is provenance of the
  operator report rather than a substitute for later written venue or submission approval.
- Native application evidence: the Week-9 PPTX with SHA-256
  `37981db54b36908146ad6cd6f91dcc07b1df559b16621121d01fd55113972eb0` opened in Microsoft
  PowerPoint 2016 on the project host. All `10/10` slides were inspected in the native editing
  view; the two native charts and technical-contract table rendered, no slide-boundary clipping or
  missing text was observed, and the full-screen slide show started successfully. The sealed PPTX
  was not edited. PowerPoint reported that the local Office product was not activated; this did not
  prevent opening or presentation-mode verification but remains a host-software limitation.
- Venue revalidation: official pages checked on `2026-11-26` keep EASE 2027 RENE as the strongest
  conditional scientific target. The [EASE 2027 home page](https://conf.researchr.org/home/ease-2027)
  and [official dates](https://conf.researchr.org/dates/ease-2027) schedule the Hanoi event on
  `2027-06-15` through `2027-06-18`; the RENE abstract and full-paper deadlines are `2027-02-22`
  and `2027-03-01`. The inspected
  official pages do not promise remote author presentation, so EASE cannot become the final target
  until organizers confirm remote author presentation in writing or an adviser commits to attend.
  IEEE IRAI 2027 remains a travel-safe contingency because its
  [official author page](https://irai2027.ieee-ies.org/for_authors/index.html) permits online
  presenters, but its `6`-page regular-paper limit and Responsible AI scope are a weaker fit without
  a genuine predictive/responsible-AI contribution. Its paper deadline is `2027-06-30`. IEEE
  SCEECS 2027 is removed from the active shortlist because its
  [official call](https://sceecs-info.ieeenitb.com/callforpaper) reports submissions and
  registrations closed.
- Reason: adviser acceptance and native PowerPoint behavior were explicit Week-10 open gates.
  Closing them separately preserves falsifiability while preventing venue convenience from
  overriding scientific fit.
- Alternatives considered: treat the operator report as submission authority; rewrite the sealed
  Week-9 candidate in place; select IRAI only because it supports online presentation; or select
  SCEECS after closure. These were rejected because they would respectively expand authority,
  destroy candidate identity, weaken scope fit, or ignore an elapsed deadline.
- Trade-offs and limitations: EASE offers the strongest scientific framing but may require travel,
  while IRAI offers explicit online presentation but a weaker contribution match. Adviser
  acceptance does not repair C148-05 at receipt readiness `0/21`, create positive incidents or a
  model, establish external validity, or complete venue-specific and final double-blind review.
  The package remains `not_submission_ready`.
- Expected benefit: the remaining publication path is reduced to explicit, independently testable
  gates instead of an ambiguous general approval.
- Verification/falsification: the bound PPTX hash must match the Week-9 manifest; a later native
  failure falsifies only the host/application compatibility claim. Official venue scope, dates,
  presentation mode, page limits, costs and publication terms must be rechecked immediately before
  adaptation, submission, registration or payment. The sealed Week-10 verifier still reports
  `native_powerpoint_open_verified=false` because it records the historical Week-10 checkpoint;
  that immutable historical flag must not be rewritten to simulate D-150 evidence.
- Scope/authority: D-150 authorizes canonical documentation, local read-only presentation and
  venue review, plus repository commit, push, PR and merge under the user's existing explicit PR
  and merge instruction. It authorizes no receipt retrieval, runtime, model training, evidence
  relabeling, external upload, submission, publication, registration or payment.

## D-151 - Week 11 EASE adaptation preparation remains fail-closed

- Date: `2026-11-26`
- Decision: prepare a deterministic EASE 2027 RENE requirement-gap matrix and an identity-free,
  unsent organizer-query draft before creating any venue-specific manuscript. The package lives at
  `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-11/` and remains derived decision support; this
  decision is the canonical authority record.
- Official-source finding: the [EASE 2027 RENE call](https://conf.researchr.org/track/ease-2027/ease-2027-reproducibility-and-negative-results)
  was inspected on `2026-11-26`. It requires PDF submission through EasyChair, at most ten main-text
  pages plus two reference-only pages, the ACM `sigconf,review,anonymous` template, double-anonymous
  review, SIGSOFT open-science compliance, and at least one registered author presentation. The
  abstract and paper deadlines are `2027-02-22` and `2027-03-01` AoE; camera-ready and early
  registration dates remain TBA. The page does not promise remote author presentation. An ACM ICPS
  APC may apply.
- Scientific-fit decision: RENE remains the conditional primary target because the paper exposes
  actuation-versus-manifestation boundaries, fail-closed denominators, and layered reproducibility.
  The route is high risk if framed as a small-sample null-effect paper: the official call says that
  an underpowered sample alone is not a suitable negative-result contribution. Any adaptation must
  center informative boundary conditions and methodological recommendations, preserve `0/15` as a
  bounded observed outcome, and avoid equivalence, no-effect, or universal-null language.
- Blocking sequence: before ACM conversion, either an adviser commits to present in Hanoi or the
  organizers confirm in writing that remote author presentation satisfies proceedings inclusion;
  advisers must then approve the methodological RENE framing. Registration/APC exposure,
  anonymized history-free artifact preparation, AI-assistance disclosure, and final double-blind
  review remain later gates.
- Reason: formatting a paper before participation and scope fit are resolved would spend effort on
  a venue that may be inaccessible or scientifically unsuitable. A requirement matrix makes every
  open gate falsifiable without mutating sealed Week-9 candidates.
- Alternatives considered: immediately expand the paper to ten pages; select IRAI solely because
  it supports online presentation; send a manuscript to the chairs for informal review; or treat
  adviser acceptance as venue selection. These were rejected because the page limit is a maximum,
  IRAI remains a weaker scope match, unsolicited manuscript sharing would create external
  communication and anonymity risk, and general adviser acceptance does not answer attendance.
- Expected benefit: the next manuscript revision can target verified requirements and retain a
  clear stop condition if travel, remote presentation, cost, anonymity, or RENE framing fails.
- Trade-offs and limitations: no organizer response exists and no venue is final. Official terms
  can change. Receipt readiness remains `0/21`; the package remains `not_submission_ready`. The
  Week-11 draft message contains placeholders and `communication_sent=false`.
- Verification/falsification: `python p0-env/scripts/verify-d148-week11-ease-preparation.py` must
  validate the official requirement tokens, ten-gap matrix, unsent state, metadata, portable
  manifest, D-151 canonical records, and Week-10 dependency. The LF-portable four-payload manifest
  has SHA-256 `673972ebe8f0bbdd4a35734c14c0c6b196cbe10928a1866a04c7199a44324f66`.
  Any later official-policy change or organizer response requires a new dated decision instead of
  rewriting this snapshot.
- Scope/authority: D-151 authorizes local documentation, deterministic verification, repository
  commit, push, PR and merge under the user's continuing instruction. It authorizes no external
  message, manuscript or artifact upload, submission, publication, registration, payment, receipt
  retrieval, runtime, model training, evidence relabeling or D-147 reopening.

## D-152 - Venue-neutral academic output hardening

- Date: `2026-11-28`
- Decision: stop optimizing the scientific narrative for a named conference and consolidate the
  verified D-148 manuscript, Week-9 technical method detail and bounded related work into one
  venue-neutral academic-review package under
  `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-12/`. The package status is
  `academic_review_ready_but_not_submission_ready`.
- Reason: conference formatting is a distribution constraint, not evidence of academic quality.
  The project first needs one defensible paper in which the research problem, research questions,
  prior-work gap, treatment and workload contracts, physical-effect gate, frozen-SLO outcome,
  denominator rules, descriptive results, interpretation and limitations form a single auditable
  chain.
- Alternatives considered: continue EASE-specific adaptation; open a new experiment; retain the
  four-page review PDF plus a separate technical addendum; or promote the visually polished
  package to submission-ready status. These were rejected because the venue remains conditional,
  runtime is not authorized, fragmented method detail weakens independent review, and visual
  completeness cannot repair C148-05.
- Academic result: the English paper contains three answerable research questions, nine scholarly
  references, the exact treatment/workload/effect/SLO contracts, the six descriptive CPU cells,
  all five threat categories and explicit operational/ethical boundaries. Its strongest
  contribution is methodological: separate treatment request, measured actuation, service
  manifestation, validity accounting and reproducibility layers before downstream model claims.
  The observed `0/15` remains bounded to the tested host and profiles and is not statistical
  equivalence, a universal null, a causal estimate or model evaluation.
- Literature boundary: D152 added primary publication records for Loki, Legolas, MicroFI and a
  cloud-native chaos-engineering workload study to the five already verified D-148 sources. These
  sources position the experiment against injection precision, workload-sensitive observation,
  RCA/agent systems and proactive-SLO evaluation. D152 does not claim a systematic literature
  review.
- Reproducibility and presentation: tracked sources and deterministic manuscript checks pass. The
  editable DOCX and eight-page Letter PDF use Times New Roman 12 pt body text, numbered black
  headings, justified paragraphs and one explicit descriptive-results table. Every rendered page
  was visually inspected after correction of a title-border, alternating-header and literal
  Markdown-marker defect. Windows had no LibreOffice installation, so the DOCX was exported with
  Microsoft Word and rasterized with the bundled Poppler; the host-specific presentation fallback
  is recorded separately from scientific derivation.
- Evidence boundary: `35 = 21 valid + 14 invalid`, including six valid normals and 15 valid fault
  runs; manifestation remains `0/15`; receipt readiness remains `0/21`; D-147 remains terminally
  stopped at `3/6`; D-064 remains future `60 + 60`. No run, threshold, label, Dataset entry or
  sealed historical artifact was changed.
- Verification/falsification: `python p0-env/scripts/verify-d148-week12-academic-output.py` must
  pass the Week-9 dependency, manuscript contract tokens, overclaim guards, bibliography,
  metadata authority, portable nine-payload manifest, DOCX structure, identity scan, PDF text and
  the visual-QA record bound to eight PNG page hashes. The manifest SHA-256 is
  `caa2ad4d0b93b94349cd081aafb2ce77d3be565d07641584a3639d7836764e33`.
- Trade-offs and limitations: the package is suitable for academic review, course assessment and
  later venue conversion, but author identity is still an anonymous placeholder. It is not a
  venue-compliant anonymous export, public artifact, receipt-complete reconstruction or external
  submission. A later venue may require different formatting, a fuller literature review or
  additional adviser-approved framing.
- Expected benefit: academic quality can now be reviewed independently of travel, registration,
  page-template and conference-policy decisions, while every unsupported claim remains visibly
  blocked.
- Scope/authority: D-152 authorizes local document generation, deterministic verification,
  Desktop convenience copies, and repository commit, push, PR and merge under the user's continuing
  instruction. It authorizes no runtime, receipt recovery, evidence relabeling, external message,
  upload, submission, publication, registration or payment.

## D-153 - Türkçe akademik çıktı öğrenme ve savunma rehberi

- Date: `2026-11-28`
- Decision: derive a Turkish learning and defense guide from the verified D-152 Week-12 academic
  package under `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-13/`. The guide explains the
  evidence chain, terminology, defensible interpretations, common overclaims, falsification steps
  and thesis-defense answers. It is an educational presentation layer, not a new scientific result.
- Reason: the English venue-neutral paper is auditable but makes the project's layered validity and
  reproducibility boundaries harder for the user to learn and defend quickly. A Turkish guide
  converts the same evidence into a teaching sequence without changing canonical claims.
- Alternatives considered: literal sentence-by-sentence translation; a short glossary only; or
  editing the Week-12 English manuscript in place. Literal translation would preserve language but
  not necessarily understanding, a glossary would not connect evidence to claims, and editing the
  Week-12 source would blur the stable academic candidate with a pedagogical derivative.
- Evidence and claim boundary: `35 = 21 valid + 14 invalid`, six valid normals, 15 valid fault runs,
  `0/15` manifestation, `0/21` receipt readiness, D-147 stopped at `3/6`, and D-064 future
  `60 + 60` remain unchanged. The guide explicitly blocks statistical-equivalence, universal-null,
  causal, model-performance, network-delay-result and external-validity claims.
- Expected benefit: the user can explain why actuation is not manifestation, why validity accounting
  is not treatment success, why no model metric is eligible, and how tracked replay differs from
  receipt-level replay. The defense questions make those distinctions independently testable.
- Trade-offs and limitations: the guide is longer than a literal summary and retains selected
  English technical terms where they prevent ambiguity. It does not replace the English manuscript,
  canonical governance documents, a systematic literature review or a venue-specific submission.
- Verification/falsification: `python p0-env/scripts/verify-d148-week13-turkish-guide.py` must chain
  the Week-12 verifier, require the fixed evidence tokens and authority flags, check four DOCX tables,
  inspect PDF text/page bounds, bind every visually inspected PNG hash and validate the portable
  six-payload manifest. Its SHA-256 is
  `f8a0f8f67341b16bda8c11011269c9bc9991239bf32afee6c741a3b50f71ff0b`. A disagreement with
  canonical counts must fail closed.
- Scope/authority: D-153 authorizes local document generation, full-page visual QA, Desktop
  convenience copies, deterministic verification and repository commit/push/PR/merge under the
  user's continuing instruction. It authorizes no runtime, receipt recovery, evidence relabeling,
  external message, upload, submission, publication, registration or payment.

## D-154 - Açık veri setiyle çevrimdışı tez kapsamı, SIU 2027 ara çıktısı ve üç kişilik ekip

- Durum: **Kabul edildi (`2026-12-13`, `umutzaif`; geçici kabul kuralına göre)**. Taslak
  `2026-12-10` tarihinde kullanıcının isteğiyle hazırlandı. `CikolataliPuding` ve `selameddin`
  onayı veya itirazı G1'den önce beklenmektedir.
- Kabul kuralı (kullanıcı kararı `2026-12-13`): iki ekip üyesi `2026-12-13` haftasında yarışmada
  olduğu için D-154'ü kullanıcı (`umutzaif`) tek başına yazılı olarak kabul edebilir. Diğer iki üye
  döndüklerinde, en geç G1'den (`2027-01-04`) önce, kabulü yazılı olarak onaylar veya belirli bir
  maddeye itiraz eder. İtiraz edilen madde için yeni bir karar kaydı açılır; o ana kadar yapılan iş
  ve kanıt silinmez, ancak itiraz edilen maddeye dayanan sonuçlar G1'den önce yeniden
  değerlendirilir. Onay veya itiraz gelmeden G1 geçilmiş sayılmaz.
- Karar:
  1. **Kapsam:** D-112'nin "feature/model/LLM/RCA yeni kapsam kararı olmadan gelecek çalışmadır"
     sınırı, yalnız **çevrimdışı açık veri** üzerinde açılır. Birincil aday RCAEval RE2'dir; uygunluğu
     G0a kapısında doğrulanır. Canlı ortam kapıları (D-063, D-064 canlı toplama koşulları, D-112,
     D-147, D-149 ve AGENTS.md mentör kapıları) değişmez. D-147 yeniden açılmaz; canlı koşu, fault
     injection, runtime veya yeni run ID bu karar kapsamında yoktur.
  2. **Ara çıktı:** Proaktif RCA tez planının Faz 0, Faz 1 ve baseline adımı, SIU 2027'ye
     (son tarih `2027-02-01` 23:59 TSİ, 4 sayfa, Türkçe, çift kör) ara bildiri olarak hazırlanır.
     Plan A: manifestation etiketli erken uyarı değerlendirmesi. Plan B (G0a geçilemezse): mevcut
     D-148 CPU bulgusunun Türkçe bildirisi. Aynı içerik değerlendirme sürerken EASE 2027'ye
     gönderilmez. D-151 EASE 2027 yolu ertelenmiştir (kullanıcı kararı `2026-12-13`): SIU
     değerlendirmesi sonuçlanana kadar EASE için uyarlama veya gönderim yapılmaz; yeniden açılması
     yeni bir karar kaydı ve güncel resmi kaynak doğrulaması gerektirir.
  3. **Ekip:** Katkıcılar `umutzaif` (bilimsel sözleşme, etiketleme, yazım, gönderim),
     `CikolataliPuding` (veri hattı, ML baseline'ları, şekiller) ve `selameddin` (literatür, eşik
     kuralı baseline'ı, şablon, bağımsız yeniden üretim). Her iş paketinin bir sahibi ve ayrı bir
     gözden geçireni vardır. Dış iletişim, repo daveti ve CMT gönderimi yalnız kullanıcı tarafından
     yapılır.
     - Yazar sırası (kullanıcı kararı `2026-12-13`): Umut ZAİF, Egemen KORKMAZ, Selameddin TİRİT,
       Muhammed BAYKARA. Muhammed BAYKARA dış katkıcıdır (kullanıcı kararı
       `2026-12-13`): ekip üyesi değildir, D-154 kabulüne katılmaz, iş paketi sahibi değildir ve
       depoya davet edilmez. Yazarlığı gerektiren katkının türü G4'ten (`2027-01-29`) önce yazılı
       olarak kaydedilir; danışmanlık veya mentörlük rolü üstlenmez.
     - Tez sahibi (kullanıcı kararı `2026-12-13`): Umut ZAİF. Kurumsal tez tesliminin danışman
       gerektirip gerektirmediği açık sorudur.
  4. **Analiz ön kaydı (veriye bakılmadan bağlayıcı):**
     - Pozitif etiket D-005 `failure_manifestation` anıdır; `injection_start` pozitif sayılmaz.
     - Her sistem için SLO sözleşmesi, manifestation sonuçları görülmeden versiyonlu dosya olarak
       dondurulur.
     - Pencere, gözlem ve ufuk D-006'dır (5 sn, 150 sn, 30 sn; 15 ve 60 sn duyarlılık).
     - Bölme birimi D-007'ye göre bağımsız olaydır. Bir fault vakasının enjeksiyon öncesi kısmı,
       aynı vaka pozitif olarak da kullanılıyorsa bağımsız normal kontrol sayılmaz.
     - **Normal kontrol kuralı (seçenek B, yedek A; kullanıcı seçimi `2026-12-11`):** RE2'de ayrı
       hatasız koşu bulunmadığı için normal kontroller önceden rol ayrımıyla elde edilir.
       - B: Manifestation etiketlemesinden önce, sabit tohum `20261211` ile, her sistemden 20 olmak
         üzere 60 vaka fault tipine göre olabildiğince dengeli seçilir. Bu vakalar yalnız enjeksiyon
         öncesi kısımlarıyla normal kontrol olarak kullanılır ve hiçbir zaman pozitif sayılmaz.
         Kalan 210 vaka pozitif adayıdır. Rol listesi ve hash'i etiketlemeden önce commit edilir.
         Rol ayrımı ile test ayrımı birlikte ve sistem bazında katmanlı yapılır; test kümesi her iki
         rolden vaka içerir.
       - B'nin ön koşulları (G0a'da veriyle doğrulanır, sonuçlara bakılmadan): (1) her vaka ayrı
         bir koşudur; ardışık vakaların enjeksiyon öncesi dönemi önceki vakanın enjeksiyon sonrası
         kaydıyla çakışmaz. (2) Her normal rol vakasında en az 600 sn kullanılabilir enjeksiyon
         öncesi süre vardır (eşik kullanıcı tarafından `2026-12-13` tarihinde onaylandı; veriye
         bakılmadan önce sabitlenmiştir).
       - A (yedek): ön koşullardan biri tutmazsa rol ayrımı yapılmaz, 270 vakanın tamamı pozitif
         adayı olur. Enjeksiyon öncesi kısımlarla hesaplanan yanlış alarm sonuçları "keşif amaçlı;
         D-064 normal kontrol koşulunu karşılamaz" olarak etiketlenir.
       - Pozitif sayısı 60'ın altında kalırsa pozitif sonuçlar keşif amaçlı etiketlenir; normal
         rol vakaları pozitif sayısını artırmak için geri alınmaz.
     - **G0a yapısal sonucu ve protokol sapması (`2026-12-15`):** Zenodo 14590730'dan indirilen
       RE2-SS, RE2-OB ve RE2-TT zip'leri yayımlanmış md5 değerleriyle eşleşti.
       `p0-env/scripts/d154-g0a-re2-inventory.py` yalnız yapıyı ve enjeksiyon öncesi değerleri
       okudu; enjeksiyon sonrası metrik değerleri okunmadı. Çıktılar
       `p0-env/artifacts/D154-SIU2027-PAPER/g0a/` altındadır. Bulgular: 270 vaka, 1 sn örnekleme,
       her vakada 720 sn enjeksiyon öncesi veri (ön koşul 2 her üç sistemde sağlandı). Ön koşul 1
       OB ve TT'de sağlandı; SS'de tek ihlal var: `orders_disk/2` kaydı `orders_disk/1`
       enjeksiyonundan sonra başlıyor ve 311 sn örtüşüyor.
       - Sapma (kullanıcı kararı `2026-12-15`): ihlal tek vakalık bir veri kusuru olduğu için A'ya
         geçilmez; B uygulanır ve `RE2-SS/orders_disk/2` normal rol havuzundan dışlanır (pozitif
         adayı olarak kalabilir). Bu sapma, rol seçimi, SLO tanımı ve manifestation etiketlemesinden
         önce yalnız yapısal bir bulguya dayanarak kaydedilmiştir ve bildiride açıkça raporlanır.
         Ön koşul metni ihlal düzeyini ayırmadığı için sapma niteliğindedir; kuralın kendisi
         değiştirilmez.
       - P3 için girdi: kullanıcıya dönük hata sütunu (`<giriş>_error`) SS'de 23, OB'de 12, TT'de 3
         vakada yoktur; SLO tanımı gecikme sütunlarına dayanmalıdır. OB'de `checkoutservice_cpu/2`
         (209 sn) ve `checkoutservice_mem/2` (283 sn) vakalarının enjeksiyon sonrası kaydı kısadır.
         Giriş servisleri: SS `front-end`, OB `frontend`, TT `ts-ui-dashboard`.
       - G0b (erken sinyal) SLO dosyaları dondurulduktan sonra ayrıca değerlendirilir; G0a
         sonucu G0b'yi geçilmiş saymaz.
     - Test kümesi `2027-01-04` tarihinde ayrılır, hash'i kaydedilir ve `2027-03-05` tarihinde tezin
       tüm modelleri için bir kez açılır. SIU bildirisi test kümesini kullanmaz; yalnız geliştirme
       kümesinde olay bazlı çapraz doğrulama sonuçları raporlar.
     - D-064 hedefi (60 bağımsız pozitif, 60 bağımsız normal) değişmez. Sağlanamazsa sonuçlar
       keşif amaçlı etiketlenir; hedef küçültülmez.
     - LLM kullanımı D-008'e uyar; model sürümü sabitlenir, çıktılar önbelleğe alınır.
  4b. **Danışman ve mentör sürecinin sona ermesi:** kullanıcı `2026-12-10` tarihinde projenin artık
     danışman ve mentörlerle birlikte ilerlemeyeceğini bildirdi. Bu bir operatör beyanıdır; yazılı
     bir kapanış belgesi yoktur. Geçmiş mentör ve danışman kayıtları (D-112, D-116, D-121, D-150)
     tarihsel kanıt olarak değişmez. Bu kararlarla konan bilimsel geçerlilik kapıları (bağımsız
     birim, sağlık yolu ayrımı, headroom, koşu sayısı durdurma kuralı, 60+60 hedefi) ekibin kendi
     standardı olarak bağlayıcı kalır; kullanıcı bunu `2026-12-10` tarihinde açıkça onayladı.
     Kaldırılmaları veya değiştirilmeleri ayrı bir karar ister.
     Danışman veya mentör onayı isteyen adımların yerini üç ekip üyesinin yazılı onayı alır; dış
     bakış eksikliği, her iş paketinde sahibinden farklı bir gözden geçiren ve `selameddin`'in
     bağımsız yeniden üretimiyle kısmen telafi edilir.
  5. **Karar kapıları:** G0a veri uygunluğu ve G0b erken sinyal (`2026-12-21`; 20 olaylık ön
     örnekte enjeksiyon ile ilk ihlal arası medyan süre 30 sn ufkun altındaysa iddia "kısa ufuklu
     tespit" olarak adlandırılır, D-004; G0a ayrıca normal kontrol kuralındaki B ön koşullarını
     denetler ve B ya da A seçimini kayda geçirir), G1 veri dondurma (`2027-01-04`; B seçildiyse
     rol listesi hash'i dahil), G2 baseline dondurma
     (`2027-01-10`), G4 gönderim (`2027-01-29`), G5 tez model dondurma ve test açılışı
     (`2027-03-05`).
  6. **Hafif yönetişim:** Çevrimdışı analizde koşu bazlı ön kayıt ve kapanış kararları yerine bu
     tek analiz ön kaydı ve yukarıdaki kapılar kullanılır. Ön kayıttaki bir maddenin değişmesi yeni
     bir karar gerektirir.
- Gerekçe: D-147 sonrasında kendi ortamında normal toplama 3/6'da durdu ve headroom hesaplanamıyor.
  Açık veri, D-064 ölçeğinde bağımsız olay sağlayabilecek tek gerçekçi yoldur. Projenin
  actuation/manifestation ayrımı açık verinin enjeksiyon anına dayalı etiketlerine yöntemsel katkı
  sağlar. SIU ara bildirisi tezin ilk adımlarını erken bir hakem değerlendirmesine açar.
- Değerlendirilen alternatifler: kendi ortamında yeni veri toplamak (D-147 sonrası takvim ve
  geçerlilik riski yüksek), yalnız EASE yolunu sürdürmek (katılım belirsiz, tez ilerlemez), yalnız
  Plan B bildirisi (konu uyumu zayıf, teze yeni katkı yok), SIU için test kümesini Ocak'ta açmak
  (tezin görülmemiş test ilkesini bozar), koşu bazlı ön kaydı çevrimdışı işe de uygulamak
  (takvime sığmaz, yeni bilgi eklemez). Normal kontrol için ayrıca: başka bir açık veri setinin
  normal dönemleri (farklı sistem, RE2 modelinin yanlış alarmını ölçmez), kendi ortamında normal
  koşular (canlı runtime gerektirir, takvime sığmaz) ve yanlış alarm iddiasını tamamen bırakmak
  (RQ2'nin asıl sorusunu düşürür) reddedildi.
- Ödünleşimler: açık veri başka bir ekibin başka bir ortamda ürettiği veridir; sonuçlar kendi ortamımıza
  genellenemez. Ani enjeksiyonlar erken sinyal içermeyebilir. SIU yalnız çapraz doğrulama sonucu
  raporlar; bu, bağımsız test kadar güçlü değildir. B yolu pozitif adayları 270'ten 210'a
  düşürür; 60 pozitif için kalan vakaların en az yaklaşık %29'u manifestation üretmelidir.
  Üç kişilik ekip koordinasyon yükü getirir.
- Beklenen fayda: model, LLM ve RCA soruları canlı ortam kapılarını gevşetmeden açılır; test
  kümesi tezin tek değerlendirmesine saklanır; bağımsız yeniden üretim yazıdan önce yapılır.
- Olası sınırlılıklar: danışman ve mentör olmadan kapsam, yöntem ve yazım kararları ekip dışından
  denetlenmez. Kurumsal bir tez teslimi danışman gerektiriyorsa Nisan tez hedefi bu karar
  kapsamında güvence altında değildir. RCAEval belgeleri `2026-12-11` tarihinde okundu (#182):
  RE2'de 270 vaka var, veri lisansı kaynaklar arasında tutarsız (Zenodo CC BY 4.0, README ve
  Hugging Face MIT) ve ayrı hatasız koşu yok. Örnekleme aralığı, kullanıcıya dönük metrik adları
  ve enjeksiyon öncesi süre henüz veriyle doğrulanmadı. SIU koşulları `2026-12-10` tarihinde resmi siteden
  okundu ve "Planlandı" etiketlidir; gönderim öncesi yeniden doğrulanmalıdır.
- Doğrulama/falsifikasyon: kabul öncesinde `p0-env/scripts/verify-mentor-feedback-policy.ps1`
  geçmelidir. Test kümesi hash'i G1'de kaydedilir; SIU bildirisinde test kümesinden türetilmiş bir
  sayı bulunması, SLO dosyalarının manifestation sonuçlarından sonra değişmesi, rol listesinin
  etiketleme sonuçlarından sonra değişmesi, bir vakanın hem pozitif hem normal kontrol olarak
  kullanılması, A yolunda yanlış alarm sonucunun keşif etiketi olmadan raporlanması veya G1'in
  diğer iki üyenin yazılı onayı ya da itirazı kaydedilmeden geçilmiş sayılması bu kararı ihlal eder.
- Kapsam/yetki: kabul, yalnız RCAEval RE2 üzerinde çevrimdışı veri indirme, ayrıştırma,
  manifestation etiketlemesi ve baseline model eğitimini, yukarıdaki kapılara bağlı olarak açar.
  LLM çağrısı, dış iletişim, yükleme, bildiri gönderimi, kayıt veya ödeme her biri için ayrıca
  açık kullanıcı onayı gerekir. Canlı runtime, fault injection veya yeni run ID yetkisi hiçbir
  koşulda vermez.
