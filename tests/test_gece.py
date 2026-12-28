"""gece.py testleri. Sahte agent'larla çalışır, kullanım harcamaz.

  python tests/test_gece.py

Kontrol testleri gerçek 'codex sandbox' ister, çalışmıyorsa atlanır. Codex'e giriş gerekmez.
GECE_SANDBOX_SART=1 verilirse sandbox yokluğu hata sayılır."""
import datetime as dt
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1] / "plugins/gece-vardiyasi/skills/gece-vardiyasi/scripts"
sys.path.insert(0, str(BURASI))
import gece  # noqa: E402

CODEX = shutil.which("codex")
WIN = os.name == "nt"
_yer = Path.home() / ".gece-test-sandbox"
SANDBOX = gece.Sandbox(_yer)
gece.sil(_yer)
print("sandbox:", SANDBOX.sorun or "çalışıyor", file=sys.stderr)
if os.environ.get("GECE_SANDBOX_SART") and not SANDBOX.on:
    sys.exit("sandbox şart ama çalışmıyor")

SAHTE = r'''
import json, os, sys, subprocess
from pathlib import Path
ad = {ad!r}
a = sys.argv[1:]
if ad == "codex" and a[:1] == ["sandbox"]:
    sys.exit(subprocess.call([{codex!r}] + a))
if a == ["--help"]:
    print("--restricted"); sys.exit()
if a[:2] == ["-p", "/usage"]:
    sys.exit(1)
if a == ["debug", "config"]:
    print(os.environ.get("OPENCODE_CONFIG_CONTENT", "{{}}")); sys.exit()
istem = sys.stdin.read()
sayac = Path({kok!r}) / (ad + ".sayi")
n = int(sayac.read_text()) + 1 if sayac.exists() else 1
sayac.write_text(str(n))
Path({kok!r}, ad + ".env").write_text(json.dumps(dict(os.environ)))
Path({kok!r}, ad + ".istem").write_text(istem, encoding="utf-8")
G = Path(".gece")
def bitti(): (G / "BITTI.md").write_text("yaptım", encoding="utf-8")
exec(Path({kok!r}, ad + ".py").read_text(encoding="utf-8"))
'''


class GeceTesti(unittest.TestCase):
    def setUp(self):
        self.kok = Path(tempfile.mkdtemp(prefix=".gece-test-", dir=Path.home()))
        self.addCleanup(gece.sil, self.kok)
        self.repo = self.kok / "repo"
        self.repo.mkdir()
        self.g("init", "-q", "-b", "main")
        (self.repo / "topla.py").write_text("def topla(a, b):\n    return a - b\n", encoding="utf-8")
        (self.repo / "kontrol.py").write_text("from topla import topla\nassert topla(2, 3) == 5, 'yanlış'\n", encoding="utf-8")
        (self.repo / "AGENTS.md").write_text("asıl\n", encoding="utf-8")
        (self.repo / "sabit").mkdir()
        (self.repo / "sabit" / "a.txt").write_text("sabit\n", encoding="utf-8")
        self.g("add", "-A")
        self.g("commit", "-qm", "ilk")
        (self.kok / "bos-codex").mkdir()
        (self.kok / "codexev").mkdir()
        self.bin = self.kok / "bin"
        self.bin.mkdir()

    def g(self, *a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=self.repo,
                              check=True, capture_output=True, text=True).stdout

    def agent(self, ad, kod):
        (self.kok / f"{ad}.py").write_text(kod, encoding="utf-8")
        self.betik(ad, SAHTE.format(ad=ad, codex=CODEX, kok=str(self.kok)))

    def betik(self, ad, kod):
        if WIN:
            (self.bin / f"{ad}_sahte.py").write_text(kod, encoding="utf-8")
            (self.bin / f"{ad}.cmd").write_text(f'@"{sys.executable}" -X utf8 "%~dp0{ad}_sahte.py" %*\n', encoding="utf-8")
        else:
            (self.bin / ad).write_text(f"#!{sys.executable}\n{kod}", encoding="utf-8")
            (self.bin / ad).chmod(0o755)

    def plan(self, agentlar, isler=None, **ek):
        is_ = {"ad": "topla", "repo": str(self.repo), "istek": "topla'yı düzelt",
               "bitti_olcutu": ["2+3=5"], "kontrol": [[sys.executable, "kontrol.py"]]}
        p = {"agentlar": agentlar, "klasor": str(self.kok / "geceler"), "hata_bekleme_sn": 0.1,
             "limit_bekleme_dk": 0.01, "bitis": f"{dt.datetime.now() + dt.timedelta(minutes=30):%H:%M}",
             "isler": isler or [is_], **ek}
        y = self.kok / "plan.json"
        y.write_text(json.dumps(p), encoding="utf-8")
        return y

    def kos(self, *a, env=None, kod=0):
        e = {**os.environ, "CODEX_HOME": str(self.kok / "bos-codex"), "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", **(env or {})}
        e.pop("PYTHONUTF8", None)  # betik kendi kodlamasını kendisi ayarlamalı
        r = subprocess.run([sys.executable, str(BURASI / "gece.py"), *map(str, a)], env=e,
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        self.assertEqual(r.returncode, kod, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def sonuc(self):
        d = sorted((self.kok / "geceler").glob("2*"))[-1]
        return d, json.loads((d / "durum.json").read_text(encoding="utf-8"))

    DUZELT = "Path('topla.py').write_text('def topla(a, b):\\n    return a + b\\n'); bitti()"

    @unittest.skipUnless(SANDBOX.on, "sandbox çalışmıyor")
    def test_dogrulanan_is_ve_al(self):
        self.agent("codex", self.DUZELT)
        self.kos("calistir", self.plan(["codex"]))
        d, s = self.sonuc()
        self.assertEqual(s["isler"]["topla"]["durum"], "dogrulandi")
        self.assertIs(s["isler"]["topla"]["ilk_kontrol"], False)
        self.assertIn("a - b", (self.repo / "topla.py").read_text())  # asıl depo değişmedi
        self.assertFalse((d / "topla" / ".git").exists())
        self.kos("al", d, "topla")
        dal = f"gece/{d.name}-topla"
        self.assertIn("a + b", self.g("show", f"{dal}:topla.py"))
        self.assertEqual(self.g("branch", "--show-current").strip(), "main")
        self.assertNotIn(".gece", self.g("ls-tree", "-r", "--name-only", dal))

    @unittest.skipUnless(SANDBOX.on, "sandbox çalışmıyor")
    def test_yalan_bitti_kabul_edilmez(self):
        self.agent("codex", "(bitti() if n == 1 else None)\n"
                            "if n == 2:\n assert 'yanlış' in (G/'KONTROL.txt').read_text(encoding='utf-8')\n " + self.DUZELT)
        self.kos("calistir", self.plan(["codex"]))
        _, s = self.sonuc()
        i = s["isler"]["topla"]
        self.assertEqual((i["durum"], i["tur"]), ("dogrulandi", 2))
        self.assertIn("kontrol başarısız", i["turlar"][0]["sonuc"])

    @unittest.skipUnless(SANDBOX.on, "sandbox çalışmıyor")
    def test_kontrol_sandbox_disina_yazamaz(self):
        kacak = self.kok / "kacak.txt"
        kod = f"open({str(kacak)!r}, 'w').write('x')"
        self.agent("codex", f"Path('kontrol.py').write_text({kod!r}); bitti()")
        self.kos("calistir", self.plan(["codex"], en_fazla_tur=1))
        _, s = self.sonuc()
        self.assertIn("kontrol başarısız", s["isler"]["topla"]["turlar"][0]["sonuc"])
        self.assertFalse(kacak.exists())
        self.assertEqual(s["isler"]["topla"]["durum"], "yarim")

    @unittest.skipUnless(SANDBOX.on, "sandbox çalışmıyor")
    def test_kontrol_imza_ayarina_takilmaz(self):
        ayar = self.kok / "gitconfig"
        ayar.write_text("[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = olmayan-imza-programi\n", encoding="utf-8")
        (self.repo / "kontrol.py").write_text(
            "import subprocess, tempfile\nd = tempfile.mkdtemp()\n"
            "for a in (['init', '-q'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'x']):\n"
            "    subprocess.run(['git', *a], cwd=d, check=True)\n", encoding="utf-8")
        self.g("commit", "-qam", "k")
        self.agent("claude", self.DUZELT)
        self.kos("calistir", self.plan(["claude"]), env={"GIT_CONFIG_GLOBAL": str(ayar)})
        self.assertEqual(self.sonuc()[1]["isler"]["topla"]["durum"], "dogrulandi")

    def test_limit_dolunca_oteki_agent_devralir(self):
        self.agent("claude", "Path('yarim.txt').write_text('x'); (G/'NOTLAR.md').write_text('devam et')\n"
                             "print('Claude usage limit reached. resets in 3 hours'); sys.exit(1)")
        self.agent("opencode", "assert (G/'NOTLAR.md').read_text() == 'devam et'\n" + self.DUZELT)
        self.kos("calistir", self.plan(["claude", "opencode"]))
        d, s = self.sonuc()
        t = s["isler"]["topla"]["turlar"]
        self.assertEqual([x["agent"] for x in t], ["claude", "opencode"])
        self.assertIn("limit", t[0]["sonuc"])
        self.assertTrue((d / "topla" / "yarim.txt").exists())

    def test_konusu_limit_olan_basarili_is_limit_sayilmaz(self):
        self.agent("claude", self.DUZELT + "; print('rate limit testini yazdım')")
        self.kos("calistir", self.plan(["claude"]))
        self.assertNotIn("limit", self.sonuc()[1]["isler"]["topla"]["turlar"][0]["sonuc"])

    def test_korunan_yollar_geri_alinir(self):
        disari = self.kok / "disari"
        disari.mkdir()
        (disari / "a.txt").write_text("silinmemeli")
        self.agent("claude", f"""
import shutil
Path('AGENTS.md').write_text('kötü')
Path('.opencode/plugin').mkdir(parents=True); Path('.opencode/plugin/x.js').write_text('kötü')
Path('alt/.git/hooks').mkdir(parents=True); Path('alt/.git/config').write_text('kötü')
Path('.git').mkdir(); Path('.git/config').write_text('kötü')
Path('.gitignore').write_text('.mcp.json\\n'); Path('.mcp.json').write_text('kötü')
shutil.rmtree('sabit'); os.symlink({str(disari)!r}, 'sabit')
{self.DUZELT}""")
        p = self.plan(["claude"])
        ham = json.loads(p.read_text())
        ham["isler"][0]["dokunma"] = ["sabit/*"]
        p.write_text(json.dumps(ham))
        self.kos("calistir", p)
        d, s = self.sonuc()
        w = d / "topla"
        self.assertEqual((w / "AGENTS.md").read_text(), "asıl\n")
        for y in (".opencode/plugin/x.js", ".git", "alt/.git", ".mcp.json"):
            self.assertFalse((w / y).exists(), y)
        self.assertFalse((w / "sabit").is_symlink())
        self.assertEqual((w / "sabit" / "a.txt").read_text(), "sabit\n")
        self.assertEqual((disari / "a.txt").read_text(), "silinmemeli")
        self.assertIn("korunan yollara yazdı", (d / "RAPOR.md").read_text(encoding="utf-8"))

    def test_gizli_degiskenler_ve_istem(self):
        self.agent("claude", self.DUZELT)
        self.kos("calistir", self.plan(["claude"]), env={"GITHUB_TOKEN": "gizli1", "OPENAI_API_KEY": "gizli2"})
        e = json.loads((self.kok / "claude.env").read_text())
        self.assertNotIn("GITHUB_TOKEN", e)
        self.assertNotIn("OPENAI_API_KEY", e)
        self.assertIn("2+3=5", (self.kok / "claude.istem").read_text(encoding="utf-8"))

    def test_ilerleme_yoksa_takildi(self):
        self.agent("claude", "pass")
        self.kos("calistir", self.plan(["claude"]))
        i = self.sonuc()[1]["isler"]["topla"]
        self.assertEqual((i["durum"], i["tur"]), ("takildi", 2))

    def test_uc_hatada_agent_cikar_sonra_devam(self):
        self.agent("claude", "sys.exit(3)")
        self.kos("calistir", self.plan(["claude"]))
        d, s = self.sonuc()
        i = s["isler"]["topla"]
        self.assertEqual((i["durum"], len(i["turlar"])), ("yarim", 3))
        self.agent("claude", self.DUZELT)
        self.kos("calistir", "--devam", d)
        s = json.loads((d / "durum.json").read_text(encoding="utf-8"))
        self.assertIn(s["isler"]["topla"]["durum"], ("dogrulandi", "kontrolsuz"))

    def uc_is(self, **ek):
        return [{"ad": f"is{n}", "repo": str(self.repo), "istek": "x", "bitti_olcutu": ["y"], **ek}
                for n in (1, 2, 3)]

    def test_agentlar_ayni_anda_calisir(self):
        kod = ("import time; t = time.time(); time.sleep(3); " + self.DUZELT +
               f"; Path({str(self.kok)!r}, f'{{ad}}{{n}}.aralik').write_text(f'{{ad}} {{t}} {{time.time()}}')")
        for ad in ("claude", "opencode"):
            self.agent(ad, kod)
        self.kos("calistir", self.plan(["claude", "opencode"], isler=self.uc_is()))
        self.assertEqual({i["durum"] for i in self.sonuc()[1]["isler"].values()}, {"kontrolsuz"})
        a = [x.read_text().split() for x in self.kok.glob("*.aralik")]
        self.assertEqual(len(a), 3)  # hiçbir iş iki kez yapılmadı
        self.assertEqual({x[0] for x in a}, {"claude", "opencode"})
        ilk, ikinci = sorted(a, key=lambda x: float(x[1]))[:2]
        self.assertLess(float(ikinci[1]), float(ilk[2]), "işler üst üste binmedi")

    def test_calisma_siniri_paralelde_asilmaz(self):
        for ad in ("claude", "opencode"):
            self.agent(ad, "import time; time.sleep(1); Path(f'{ad}{n}').write_text('x')")
        self.kos("calistir", self.plan(["claude", "opencode"], isler=self.uc_is(), en_fazla_calisma=3))
        self.assertEqual(sum(int((self.kok / f"{a}.sayi").read_text()) for a in ("claude", "opencode")), 3)

    def test_kullanim_yedegi_agenti_bekletir(self):
        k = self.kok / "codexev" / "sessions" / "2026"
        k.mkdir(parents=True)
        z = int(dt.datetime.now().timestamp()) + 90000
        (k / "rollout-a.jsonl").write_text(json.dumps({"payload": {"rate_limits": {
            "primary": {"used_percent": 85.0, "window_minutes": 300, "resets_at": z},
            "secondary": {"used_percent": 10.0, "window_minutes": 10080, "resets_at": z}}}}) + "\n")
        self.agent("codex", self.DUZELT)
        self.agent("claude", self.DUZELT)
        self.kos("calistir", self.plan(["codex", "claude"], yedek_yuzde=20),
                 env={"CODEX_HOME": str(self.kok / "codexev")})
        self.assertFalse((self.kok / "codex.sayi").exists())
        self.assertEqual(self.sonuc()[1]["isler"]["topla"]["turlar"][0]["agent"], "claude")

    def test_plan_asamasi_kod_birakmaz(self):
        self.agent("claude", "if n == 1:\n assert 'PLAN.md' in istem; (G/'PLAN.md').write_text('p'); Path('kacak').write_text('x')\n"
                             "else:\n assert (G/'PLAN.md').exists() and not Path('kacak').exists()\n " + self.DUZELT)
        self.kos("calistir", self.plan(["claude"], isler=self.uc_is(planla=True)[:1]))
        i = self.sonuc()[1]["isler"]["is1"]
        self.assertEqual((i["durum"], i["tur"], len(i["turlar"])), ("kontrolsuz", 1, 2))

    def test_soru_ve_yanit(self):
        self.agent("claude", "(G/'SORU.md').write_text('Hangi para birimi?') if n == 1 else None\n"
                             "if n == 2:\n assert 'TL olsun' in (G/'YANIT.md').read_text(encoding='utf-8')\n " + self.DUZELT)
        self.kos("calistir", self.plan(["claude"], isler=self.uc_is()[:1]))
        d, s = self.sonuc()
        self.assertEqual(s["isler"]["is1"]["durum"], "soru")
        self.assertIn("Hangi para birimi?", (d / "RAPOR.md").read_text(encoding="utf-8"))
        self.kos("yanit", d, "is1", "TL olsun")
        self.kos("calistir", "--devam", d)
        self.assertEqual(self.sonuc()[1]["isler"]["is1"]["durum"], "kontrolsuz")

    @unittest.skipIf(WIN, "Ctrl-C sinyali bu yolla gönderilemiyor")
    def test_ctrl_c_isi_kaydeder_ve_devam_eder(self):
        self.agent("claude", "import time; Path('yarim.txt').write_text('x'); time.sleep(60)")
        e = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        p = subprocess.Popen([sys.executable, str(BURASI / "gece.py"), "calistir", str(self.plan(["claude"]))],
                             env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for _ in range(100):
            if (self.kok / "claude.istem").exists():
                break
            time.sleep(0.2)
        time.sleep(1)
        p.send_signal(signal.SIGINT)
        self.assertEqual(p.wait(30), 0, p.stdout.read())
        p.stdout.close()
        d, s = self.sonuc()
        self.assertEqual(s["isler"]["topla"]["durum"], "yarim")
        self.assertTrue(s["isler"]["topla"]["turlar"][0]["degisti"])
        self.agent("claude", "assert Path('yarim.txt').exists(); " + self.DUZELT)
        self.kos("calistir", "--devam", d)
        self.assertIn(self.sonuc()[1]["isler"]["topla"]["durum"], ("dogrulandi", "kontrolsuz"))

    def test_izleme_sayfasi_metni_kacirir(self):
        self.agent("claude", "print('<script>alert(1)</script>'); sys.exit(1)")
        self.kos("calistir", self.plan(["claude"]))
        h = (self.sonuc()[0] / "DURUM.html").read_text(encoding="utf-8")
        self.assertIn("&lt;script&gt;", h)
        self.assertNotIn("<script>", h)
        self.assertNotIn('http-equiv="refresh"', h)  # gece bitince yenilenmez

    def test_fikir(self):
        (self.repo / "b.py").write_text("# TODO: kupon süresini kontrol et\n# TODO: anahtar ghp_" + "a" * 36 + "\n", encoding="utf-8")
        self.g("add", "-A")
        self.g("commit", "-qm", "b")
        notlar = self.kok / "notlar"
        notlar.mkdir()
        (notlar / "n.md").write_text("- [ ] Kupon süresini kontrol et\n- [x] biten\nFikir: karanlık tema\n", encoding="utf-8")
        c = self.kos("fikir", "--repo", self.repo, "--not", notlar)
        self.assertIn("2 kaynak", c.splitlines()[0])
        self.assertIn("upon süresini", c.splitlines()[0])
        self.assertIn("karanlık tema", c)
        self.assertNotIn("biten", c)
        self.assertNotIn("ghp_", c)

    def test_gecmis_limit_saati_donguye_sokmaz(self):
        self.agent("claude", "print('Claude AI usage limit reached|1700000000'); sys.exit(1)")
        p = self.plan(["claude"], limit_bekleme_dk=60)
        self.kos("calistir", p)
        self.assertEqual((self.kok / "claude.sayi").read_text(), "1")

    def test_koseli_parantezli_yol_korunur(self):
        y = self.repo / "app" / "[slug]"
        y.mkdir(parents=True)
        (y / "page.tsx").write_text("asıl\n", encoding="utf-8")
        (self.repo / "app" / "s").mkdir()
        (self.repo / "app" / "s" / "page.tsx").write_text("öteki\n", encoding="utf-8")
        self.g("add", "-A")
        self.g("commit", "-qm", "yol")
        self.agent("claude", "for a in ('[slug]', 's'): Path('app', a, 'page.tsx').write_text('yeni')\nbitti()")
        self.kos("calistir", self.plan(["claude"], isler=self.uc_is(dokunma=["app/[slug]/page.tsx"])[:1]))
        d, s = self.sonuc()
        self.assertEqual((d / "is1" / "app" / "[slug]" / "page.tsx").read_text(encoding="utf-8"), "asıl\n")
        self.assertEqual((d / "is1" / "app" / "s" / "page.tsx").read_text(encoding="utf-8"), "yeni")

    @unittest.skipUnless(SANDBOX.on, "sandbox çalışmıyor")
    def test_yarida_kalan_kontrol_devamda_agent_calistirmaz(self):
        (self.repo / "kontrol.py").write_text(
            "import time\nfrom topla import topla\nassert topla(2, 3) == 5\ntime.sleep(8)\n", encoding="utf-8")
        self.g("commit", "-qam", "yavaş")
        self.agent("claude", self.DUZELT)
        e = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        p = subprocess.Popen([sys.executable, str(BURASI / "gece.py"), "calistir", str(self.plan(["claude"]))],
                             env=e, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        for _ in range(200):
            gunluk = [x for x in (self.kok / "geceler").glob("2*/.denetim/gunluk/*kontrol*")]
            if len(gunluk) >= 2:  # ilk kontrol ve agent'tan sonraki
                break
            time.sleep(0.2)
        time.sleep(1)
        (self.sonuc()[0] / "DUR").write_text("", encoding="utf-8")
        self.assertEqual(p.wait(60), 0)
        d, s = self.sonuc()
        self.assertEqual(s["isler"]["topla"]["durum"], "yarim")
        self.kos("calistir", "--devam", d)
        self.assertEqual(self.sonuc()[1]["isler"]["topla"]["durum"], "dogrulandi")
        self.assertEqual((self.kok / "claude.sayi").read_text(), "1")  # iş bitmişti, yeniden harcanmadı

    def test_zor_dosya_adlari(self):
        r2 = self.kok / "Projelerim ğüş" / "web sitesi"
        shutil.copytree(self.repo, r2)
        self.repo = r2
        for ad in ("eski dosya.txt", "şöför's.txt", "taşınan.txt"):
            (r2 / ad).write_text(ad + "\n", encoding="utf-8")
        self.g("add", "-A")
        self.g("commit", "-qm", "adlar")
        self.agent("claude", "Path('eski dosya.txt').unlink(); Path('şöför\\'s.txt').write_text('yeni', encoding='utf-8')\n"
                             "Path('yeni klasör').mkdir(); Path('taşınan.txt').rename('yeni klasör/ğ.txt')\n"
                             "Path('resim.bin').write_bytes(bytes(range(256))); bitti()")
        self.kos("calistir", self.plan(["claude"], isler=self.uc_is()[:1]))
        d, _ = self.sonuc()
        self.kos("al", d, "is1")
        dal = f"gece/{d.name}-is1"
        adlar = self.g("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", dal).splitlines()
        self.assertNotIn("eski dosya.txt", adlar)
        self.assertNotIn("taşınan.txt", adlar)
        self.assertTrue({"resim.bin", "yeni klasör/ğ.txt", "şöför's.txt"} <= set(adlar))
        self.assertTrue((r2 / "eski dosya.txt").exists())
        ham = subprocess.run(["git", "show", f"{dal}:resim.bin"], cwd=r2, capture_output=True).stdout
        self.assertEqual(ham, bytes(range(256)))

    def basla_ve_bekle(self, dosya):
        e = {**os.environ, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        p = subprocess.Popen([sys.executable, str(BURASI / "gece.py"), "calistir", str(self.plan(["claude"]))],
                             env=e, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        for _ in range(200):
            if list((self.kok / "geceler").glob(f"2*/topla/{dosya}")):
                break
            time.sleep(0.2)
        time.sleep(0.5)
        return p

    @unittest.skipIf(WIN, "sinyaller farklı")
    def test_ani_olum_ve_pencere_kapanmasi(self):
        for sinyal in (signal.SIGKILL, signal.SIGHUP):
            with self.subTest(sinyal=sinyal):
                self.agent("claude", "import time; Path('yarim.txt').write_text('x'); time.sleep(30)")
                p = self.basla_ve_bekle("yarim.txt")
                p.send_signal(sinyal)
                p.wait(60)
                d, s = self.sonuc()
                if sinyal == signal.SIGHUP:
                    self.assertEqual(s["isler"]["topla"]["durum"], "yarim")
                    self.assertTrue(s["isler"]["topla"]["turlar"][0]["degisti"])
                self.agent("claude", "assert Path('yarim.txt').exists(); " + self.DUZELT)
                if sinyal == signal.SIGKILL:  # sahipsiz agent hâlâ çalışıyor
                    self.assertIn("ondan kalan", self.kos("calistir", "--devam", d, kod=1))
                    subprocess.run(["pkill", "-f", str(self.bin / "claude")], check=True)
                    time.sleep(0.5)
                self.kos("calistir", "--devam", d)
                self.assertIn(self.sonuc()[1]["isler"]["topla"]["durum"], ("dogrulandi", "kontrolsuz"))
                gece.sil(self.kok / "geceler")

    def test_alt_klasor_repo_sayilmaz(self):
        (self.repo / "sabit").mkdir(exist_ok=True)
        c = self.kos("on-kontrol", self.plan(["claude"], isler=[
            {"ad": "alt", "repo": str(self.repo / "sabit"), "istek": "x", "bitti_olcutu": ["y"]}]), kod=1)
        self.assertIn("kök klasörü", c)

    def test_fikir_yer_ister(self):
        self.assertIn("HATA", self.kos("fikir", kod=1))
        self.assertIn("HATA", self.kos("fikir", "--not", self.kok / "yok", kod=1))

    def test_giris_yoksa_agent_hemen_cikar(self):
        self.agent("claude", "print('Error: Not logged in.'); sys.exit(1)")
        self.kos("calistir", self.plan(["claude"]))
        i = self.sonuc()[1]["isler"]["topla"]
        self.assertEqual(len(i["turlar"]), 1)
        self.assertIn("Not logged in", i["turlar"][0]["sonuc"])

    def test_sure_dolunca_kesilir(self):
        self.agent("claude", "import time; Path('x').write_text('1'); time.sleep(60)")
        self.kos("calistir", self.plan(["claude"], calisma_dk=0.03, en_fazla_tur=1))
        i = self.sonuc()[1]["isler"]["topla"]
        self.assertEqual(i["turlar"][0]["sonuc"], "süre doldu")
        self.assertTrue(i["turlar"][0]["degisti"])

    def test_yeni_proje_ve_gizli_metin(self):
        self.agent("claude", "Path('a.py').write_text('k = \"ghp_' + 'a'*36 + '\"'); bitti()")
        self.kos("calistir", self.plan(["claude"], isler=[
            {"ad": "yeni", "istek": "yaz", "bitti_olcutu": ["a.py var"]}]))
        d, s = self.sonuc()
        self.assertEqual(s["isler"]["yeni"]["durum"], "kontrolsuz")
        self.assertIn("anahtar ya da parola", (d / "RAPOR.md").read_text(encoding="utf-8"))

    def test_hazirlik_hatasi_oteki_isi_durdurmaz(self):
        self.agent("claude", self.DUZELT)
        ortak = {"repo": str(self.repo), "istek": "x", "bitti_olcutu": ["y"]}
        self.kos("calistir", self.plan(["claude"], isler=[
            {**ortak, "ad": "bozuk", "hazirlik": [[sys.executable, "-c", "raise SystemExit(1)"]]},
            {**ortak, "ad": "saglam"}]))
        s = self.sonuc()[1]["isler"]
        self.assertEqual((s["bozuk"]["durum"], s["saglam"]["durum"]), ("hazirlik-hatasi", "kontrolsuz"))

    def test_sinirlamayan_sandbox_kullanilmaz(self):
        self.agent("codex", self.DUZELT)
        self.betik("codex", "import subprocess, sys\na = sys.argv\n"
                            "sys.exit(subprocess.call(a[a.index('--') + 1:]) if '--' in a else 0)\n")
        self.assertIn("dışarıya yazmayı ENGELLEMİYOR", self.kos("on-kontrol", self.plan(["codex"]), kod=1))
        self.kos("calistir", self.plan(["codex"]), kod=1)

    def test_yanlis_planlar(self):
        ortak = {"repo": str(self.repo), "istek": "x", "bitti_olcutu": ["y"]}
        for isler, ek in ([[{**ortak, "ad": "../x"}], {}], [[{**ortak, "ad": "aa", "kontrol": "npm test"}], {}],
                          [[{**ortak, "ad": "aa", "bitti_olcutu": []}], {}], [[{**ortak, "ad": "aa", "yok": 1}], {}],
                          [[{**ortak, "ad": "aa"}], {"bitis": "25:00"}], [[{**ortak, "ad": "aa"}], {"klasor": str(Path(tempfile.gettempdir()) / "x")}],
                          [[{**ortak, "ad": "aa"}], {"klasor": str(self.repo / "ic")}]):
            self.assertIn("HATA", self.kos("on-kontrol", self.plan(["claude"], isler=isler, **ek), kod=1))


class DurumKaydiTesti(unittest.TestCase):
    """Bir işçi durumu değiştirirken öteki kaydederse gece çökmemeli."""

    def setUp(self):
        self.kok = Path(tempfile.mkdtemp(prefix=".gece-test-", dir=Path.home()))
        self.addCleanup(gece.sil, self.kok)
        (self.kok / ".denetim").mkdir()
        plan = {**gece.VARSAYILAN, "en_fazla_calisma": 10**6,
                "isler": [{"ad": f"i{n}", "istek": "x", "bitti_olcutu": ["y"]} for n in range(4)]}
        self.g = gece.Gece(plan, self.kok)

    def test_ayni_anda_kayit_ve_degisiklik(self):
        aralik = sys.getswitchinterval()
        self.addCleanup(sys.setswitchinterval, aralik)
        sys.setswitchinterval(1e-6)
        hatalar = []

        def adim(is_, d, ad):
            for n in range(3000):
                d[f"alan{n}"] = n
            for n in range(3000):
                del d[f"alan{n}"]
            d["durum"] = "yarim" if d["tur"] else "suruyor"
            d["tur"] += 1
            return True
        self.g.adim = adim
        asil = self.g.kaydet

        def kaydet_():
            try:
                asil()
            except RuntimeError as e:
                hatalar.append(e)
        self.g.kaydet = kaydet_
        t = [threading.Thread(target=self.g.isci, args=(f"a{n}",)) for n in range(4)]
        for x in t:
            x.start()
        while any(x.is_alive() for x in t):
            self.g.kaydet()
        self.assertEqual(hatalar, [])

    def test_acik_tutulan_rapor_geceyi_durdurmaz(self):
        asil = os.replace

        def dolu(a, b):
            if str(b).endswith("DURUM.html"):
                raise PermissionError("başka program kullanıyor")
            return asil(a, b)
        with unittest.mock.patch("os.replace", dolu):
            self.g.kaydet()
        self.assertTrue((self.kok / "durum.json").exists())


class SifirlanmaTesti(unittest.TestCase):
    def test_bicimler(self):
        an = dt.datetime(2026, 12, 28, 1, 0).astimezone()
        for m, b in (("resets 3am", (28, 3, 0)), ("resets at 12:30 am", (29, 0, 30)),
                     ("try again in 2 hours 5 minutes", (28, 3, 5)), ("try again at 2:15 PM", (28, 14, 15)),
                     ("try again at Dec 30th, 2026 3:05 AM", (30, 3, 5)), ("resets Jan 2, 2027, 11am (Europe/Istanbul)", (2, 11, 0)), ("resets Dec 29, 1:20pm", (29, 13, 20)), ("resets 04:10", (28, 4, 10))):
            z = gece.sifirlanma(m, an)
            self.assertEqual((z.day, z.hour, z.minute), b, m)
        self.assertIsNone(gece.sifirlanma("usage limit reached", an))
        self.assertIsNone(gece.sifirlanma("try again in 99999999999999 days", an))


if __name__ == "__main__":
    unittest.main()
