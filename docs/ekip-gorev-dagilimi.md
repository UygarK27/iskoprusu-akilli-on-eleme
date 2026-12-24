# Görev dağılımı ve commit geçmişi (tek üyeli)

Hazırlayan: **Uygar Keçeli – 221401023** (grup numarası yok; tek üye).

Yönerge: **her üyenin en az bir anlamlı commit'i olmalı** (İz B). Tek üye olduğu için depo sahibi ve tek üye Uygar Keçeli'dir. Önemli olan: **commit edilen her satırı açıklayabilmek**; hocanın kuralı "satırı açıklayamıyorsanız teslim etmeyin."

## Dürüst commit geçmişi

Depo Claude (Anthropic) ile birlikte hazırlandı; bu, **Yapay Zeka Kullanım Günlüğü**'nde (`docs/ai-kullanim-gunlugu.md`) açıkça yazılıdır. Commit'ler Uygar Keçeli'nin GitHub hesabıyla ve onun isteği/yetkisiyle, Claude Code aracılığıyla atılmıştır; bu yüzden commit mesajlarının sonunda `Co-Authored-By: Claude` satırı vardır. Tarihler gerçektir, geriye dönük tarih verilmemiştir.

İlk içe aktarma birkaç mantıksal commit'e bölündü (bileşen ve testler, adillik ve raporlar, mimari ve ADR'ler, Yönetişim Dosyası, slaytlar ve teslim belgeleri). Ayrıntı için: `git log --stat`.

## Uygar'ın kendi katkısını eklemesi için öneriler

Aşağıdakiler, depoyu okuyup **kendi cümlenizle** ekleyebileceğiniz küçük ama gerçek katkılardır; her biri ayrı bir commit olabilir ve YZ günlüğüne işlenmelidir (günlükteki üç kişisel not 24.12.2026'da kendi cümlelerinizle eklendi).

| # | Somut iş | Örnek mesaj |
|---|---|---|
| 1 | Bir ADR'ye (0001 veya 0005) **kendi cümlenizle** bir alternatif ya da gerekçe ekleyin | `docs(adr): ADR-0005'e kendi alternatif değerlendirmem` |
| 2 | `tests/test_detector.py`'ye kendi bulduğunuz bir çeldirici/kör nokta testi ekleyin (geçmesi gerekmez; `expectedFailure` olarak belgelenebilir) | `test(pii_guard): ... kör nokta testi` |
| 3 | `tools/fairness_demo.py`'de bir parametreyi değiştirip sonucu `reports/` altında yeni dosyaya kaydedin ve farkı yorumlayın | `data(fairness): ... parametresiyle yeniden koşu` |
| 4 | ~~YZ günlüğündeki kendi not alanlarını doldurun~~ **Yapıldı** (24.12.2026: 2., 4. ve 12. kayıtlar; başka YZ aracı kullanılmadığı için ek satır yok) | `docs(ai-log): kendi notlarım` |

## Bilinmesi gerekenler
- Kimlik alanları README, LICENSE, `yonetisim-dosyasi/meta.json` ve YZ günlüğünde doludur; `meta.json` → `repo` alanı GitHub bağlantısıdır.
