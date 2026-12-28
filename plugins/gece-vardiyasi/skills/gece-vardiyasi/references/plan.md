# Plan alanları

Betik bilinmeyen alan görürse başlamaz, böylece yazım hatası sessizce geçmez.

## Gece

| Alan | Varsayılan | Açıklama |
| --- | --- | --- |
| `basla` | yok | Örnek `"23:30"`. Betik hemen açılır, bu saate kadar bekler |
| `bitis` | `"07:30"` | Bu saatte her şey durur. Geçmişteyse ertesi gün sayılır |
| `agentlar` | `["codex"]` | `codex`, `claude`, `opencode`, `copilot`. Hepsi aynı anda çalışır, her biri ayrı iş alır. Biri limite takılınca işi boşta kalan devralır |
| `klasor` | `~/gece-vardiyasi` | Gece klasörlerinin yeri. Geçici klasörde ya da bir deponun içinde olamaz |
| `calisma_dk` | 60 | Tek bir agent çalıştırmasının en uzun süresi |
| `en_fazla_tur` | 4 | Bir işin en çok kaç tur deneneceği |
| `en_fazla_calisma` | 20 | Bütün gecenin çalıştırma sınırı. Harcamayı azaltmak için bunu düşür |
| `kontrol_dk` | 15 | Her hazırlık ve kontrol komutunun süresi |
| `limit_bekleme_dk` | 30 | Limit mesajında saat yoksa ne kadar bekleneceği |
| `hata_bekleme_sn` | 300 | Hatadan sonra bekleme. Art arda hatada uzar, üçüncüde agent geceden çıkar |
| `yedek_yuzde` | 0 | Codex ve Claude Code'un 5 saatlik kullanımından ayrılacak pay. 20 yazılırsa %80 dolunca durur |
| `haftalik_yedek_yuzde` | 0 | Aynısı haftalık kullanım için |
| `bildirim_url` | yok | Gece bitince iş sayıları bu adrese POST edilir, örnek bir ntfy.sh konusu. İş adı ve kod gitmez |
| `env_izin` | `[]` | Adı gizli görünen ama agent'ın ihtiyaç duyduğu ortam değişkenleri |
| `isler` | zorunlu | İş listesi. Boşta kalan agent sıradakini alır |

`env_izin` içine API anahtarı koymak, abonelik yerine anahtara ücret yazdırabilir. Koymadan önce kullanıcıya sor.

## İş

| Alan | Açıklama |
| --- | --- |
| `ad` | Zorunlu. Küçük harf, rakam ve tire |
| `istek` | Zorunlu. Ne yapılacağı ve gereken bağlam |
| `bitti_olcutu` | Zorunlu. Ölçülebilir cümleler listesi |
| `repo` | Git deposunun kök klasörü. Yoksa boş bir proje açılır |
| `hazirlik` | Agent'tan önce bir kez çalışan komutlar. İnternet açıktır, sandbox yoktur |
| `kontrol` | Sandbox içinde, internetsiz çalışan komutlar. Hepsi 0 ile bitmeli |
| `planla` | `true` ise agent koddan önce `.gece/PLAN.md` yazar. Bir çalıştırma daha harcar |
| `web` | `true` ise agent web'de arama yapabilir. `copilot` ile kullanılamaz |
| `dokunma` | Değişirse geri alınacak yollar, örnek `["migrations/*", "public/logo.svg"]`. Var olan bir yol kalıp sayılmaz, `app/[slug]` olduğu gibi korunur |

`web` yalnızca aramayı açar, Codex'in kabuk komutları yine internetsizdir. Okunan bir sayfa agent'ı yanıltıp depo içeriğini aramaya ya da bir adrese yazdırabilir. Araştırma işlerini `repo` vermeden aç, özel kodla birlikte kullanacaksan önce kullanıcıya sor.

Komutlar kabuktan geçmez, `&&` ve `|` çalışmaz. Her komutu ayrı liste olarak yaz: `[["make", "lint"], ["make", "test"]]`.

## Kopyaya girmeyenler

Kopya son commit'ten alınır. Commit'lenmemiş değişiklikler, `.gitignore` içindeki dosyalar (gizli ayar dosyaları ve inen paketler gibi) ve submodule içeriği gelmez. Test bunları istiyorsa `hazirlik` ile üret. Kopyada `.git` olmadığı için sürüm geçmişine bakan testler başarısız olur.

## Gece klasörü

    2026-12-28-2340/
      RAPOR.md        her adımdan sonra yenilenir
      DURUM.html      tarayıcıda canlı izleme
      plan.json  durum.json
      sepet-kupon/  çalışma kopyası, agent notları .gece/ içinde
      .denetim/       geçmiş ve günlükler
