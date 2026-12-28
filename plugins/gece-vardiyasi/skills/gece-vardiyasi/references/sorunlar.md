# Sorunlar

Sorunu çözmek için betikteki sınırı kaldırma. Çözülmüyorsa geceyi başlatma, kullanıcıya durumu söyle.

## "sandbox YOK"

Sandbox'ı Codex sağlar, o yüzden Codex kurulu olmalı. Kontrol için Codex'e giriş yapmak gerekmez.

- Codex eskiyse kullanıcıdan güncellemesini iste.
- Windows: betik Codex'in yönetici izni isteyen `elevated` sandbox kipini kullanır, çünkü öteki kipler interneti kesmiyor. İlk sınamada Windows izin penceresi çıkabilir, kullanıcı bilgisayar başındayken sına. İzni kullanıcı kendisi verir. Olmazsa projeyi ve betiği WSL2 içinde kullan.
- Windows'ta sandbox Python'u bulamıyorsa Python kullanıcı klasöründe duruyor ya da Microsoft Store'dan gelmiş olabilir. Bütün kullanıcılara açık bir Python gerekir.
- Linux: sistemde bubblewrap olmalı.
- "internet yok" yazıyorsa bağlantıyı düzeltip yeniden sına.

Sandbox olmadan Claude Code, OpenCode ve Copilot yine çalışabilir. İşler "kontrol edilmedi" olarak kalır, kontrolü sabah farkı okuduktan sonra çalıştır.

## Agent kullanılmıyor

- Claude Code: kısıtlı kip (restricted) gerekir, güncel sürümde var.
- OpenCode: "izin ayarı doğrulanamadı" yazıyorsa sürüm izin biçimini değiştirmiş olabilir. `OPENCODE_IZIN` değerini OpenCode'un güncel izin belgesine göre düzelt.
- Copilot: izin seçenekleri eski sürümde yok, güncel sürüm gerekir.
- "giriş yapılmamış": agent'ı elle aç, giriş yap, sonra geceyi `devam` seçeneğiyle sürdür.

## "zaten çalışan bir vardiya ya da ondan kalan bir agent var"

Aynı gece başka bir pencerede sürüyor olabilir. Betik zorla kapatıldıysa agent arkada çalışmayı sürdürüyor olabilir. Kullanıcı agent sürecini kapatsın ya da bitmesini beklesin, sonra geceyi sürdür. Windows'ta bu denetim agent'ı görmez, zorla kapatmadan sonra Görev Yöneticisi'ne baktır.

## Kontrol gece başarısız, elle çalışınca geçiyor

Sandbox'ta internet yoktur, çalışma ve geçici klasör dışına yazılamaz, gizli ortam değişkenleri gelmez. Günlüğü `.denetim/gunluk/` içinde oku. Yerel ağ portu açan testler de takılabilir. Gece için bunları içermeyen bir test komutu seç.

## Betiği değiştirdiysen

Testler eklentinin GitHub deposundaki `tests` klasöründe. Sahte agent kullanır, kullanım harcamaz.
