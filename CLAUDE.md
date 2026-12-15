# Claude Code başlangıç sözleşmesi

Bu dosya operasyonel bir giriş noktasıdır; bilimsel karar veya deney sonucu kaynağı
değildir. Bir çelişkide `AGENTS.md` ve aşağıdaki kanonik belgeler üstündür. Çelişkiyi
uygulama kolaylığı için çözme; dur ve kullanıcıya bildir.

## İlk oturumda zorunlu sıra

1. Repository kökünde `powershell -ExecutionPolicy Bypass -File .\tools\invoke-agent-handoff.ps1 verify` çalıştır.
2. Doğrulama başarısızsa maddi çalışma yapma. Kaynak, Git durumu, şema veya yetki
   sapmasını raporla; güvenli checkpoint'te paketi yenilemeden devam etme.
3. `AGENTS.md` dosyasını tamamen oku ve görevle ilgili bölümleri şu kanonik
   kaynaklardan doğrula:
   - `research_decisions.md`
   - `experiment_protocol.md`
   - `dataset_card.md`
   - `results_registry.md`
   - `pilot_experiment_plan.md`
   - `literatur_degerlendirmesi.md`
   - `docs/researcher-datasheets/01-project-architecture.md`
4. Mevcut akademik çıktıya devam edilecekse önce şunları oku:
   - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-12/README.md`
   - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-12/academic-manuscript.md`
   - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-12/academic-readiness-matrix.md`
   - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-13/README.md`
   - `p0-env/artifacts/D148-COURSE-PUBLICATION-001/week-13/turkce-akademik-cikti-rehberi.md`
5. Kullanıcıdan sıradaki somut kilometre taşını teyit et. Açıkça istenmedikçe yeni
   deney, runtime, fault injection, model eğitimi, kanıt yeniden etiketleme, harici
   iletişim, dosya yükleme veya makale gönderimi yapma.

## Değişmez çalışma sınırları

- `agent-handoffs/current.json` canlı deney yetkisi vermez. Her canlı işlem için
  kanonik kapılar bağımsız yeniden kontrol edilmeli ve kullanıcıdan taze açık onay
  alınmalıdır.
- Eski run ID kullanma; kanıt silme veya yeniden etiketleme; donmuş eşikleri değiştirme;
  belgesiz araştırma kararı alma.
- Çalışma ağacındaki kullanıcı değişikliklerini koru. Commit, push, PR, merge veya
  harici iletişim için ayrıca açık yetki iste.
- Konferans tarihleri, kuralları ve uygunluk iddiaları değişken bilgidir; karar veya
  uyarlama öncesinde resmi güncel kaynaklardan yeniden doğrula.
- Her maddi güvenli kilometre taşında `current.json` paketini yenile ve verifier'ı
  yeniden çalıştır.

## Teslim çalışma alanı

Bu worktree `origin/main` tabanlı `codex/proactive-microservice-failure-research`
dalıdır. Önceki ana checkout özellikle değiştirilmemiştir; eski dalı ve kullanıcıya
ait kirli dosyaları birleştirme, temizleme ya da silme girişiminde bulunma. Aktif işin
kaynağı bu worktree olmalı, tarihsel worktree'ler yalnız gerektiğinde read-only kanıt
incelemesi için kullanılmalıdır.

## Tamamlanma ölçütü

Bir adımı tamamlandı saymadan önce ilgili deterministik verifier/testleri çalıştır,
Git diff/status çıktısını denetle, bilimsel iddiaları kanonik kaynağa bağla ve kullanıcıya
şunları ver: teknik özet, başlangıç düzeyi açıklama, bağımsız doğrulama/falsifikasyon,
savunma soruları ve **“Bu adımdan hangi bilgiyi kazandım?”** yanıtı.
