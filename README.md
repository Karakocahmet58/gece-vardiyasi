# gece-vardiyasi

Sen uyurken Codex, Claude Code, OpenCode ve Copilot'a iş yaptıran Claude skill'i. Akşam planı onaylarsın, sabah sonucu Claude ile incelersin.

A Claude skill that gives your coding agents work while you sleep. You approve a plan in the evening and review the results in the morning. The instructions are in Turkish. [English description](plugins/gece-vardiyasi/README.md).

[![CI](https://github.com/Karakocahmet58/gece-vardiyasi/actions/workflows/ci.yml/badge.svg)](https://github.com/Karakocahmet58/gece-vardiyasi/actions/workflows/ci.yml)

## Nasıl çalışır

1. Claude seninle bir plan yazar: işler, bitti sayılma ölçütleri, test komutları.
2. Ön kontrol, sandbox'ın dışarıya yazmayı ve interneti gerçekten kestiğini dener.
3. Geceyi kendi terminalinde başlatırsın. Her agent ayrı bir iş alır, limite takılanın işini öteki devralabilir.
4. Agent "bitti" dediğinde testi betik çalıştırır. Geçmezse iş agent'a geri döner.
5. Sabah rapor hazırdır. İstediğin sonucu ayrı bir dal olarak alırsın.

Neyin çalıştığı, neyin nereye gittiği ve sınırlar [eklentinin README'sinde](plugins/gece-vardiyasi/README.md#what-it-runs-sends-and-reads).

## Kurulum

Python 3.9 veya üstü, git ve giriş yapılmış en az bir agent gerekir. Testlerin gece çalışması için Codex kurulu olmalı.

```bash
claude plugin marketplace add Karakocahmet58/gece-vardiyasi
claude plugin install gece-vardiyasi@gece-vardiyasi-skill
```

Sonra Claude'a "gece vardiyası için küçük bir plan yap ve ön kontrolü çalıştır" de.

## Durum

Sürüm 0.2.0, erken bir sürüm. Testler sahte agent'larla ve gerçek Codex sandbox'ıyla çalışıyor. Gerçek agent'larla tam bir gece henüz denenmedi. İlk gece tek ve küçük bir iş ver.

## Geliştirme

```bash
pip install -r requirements-dev.txt
python tests/test_gece.py       # sahte agent'lar, kullanım harcamaz
python tools/validate.py
python tools/check_text.py      # dizinin reddettiği metinler
python tools/lint_prose.py README.md CHANGELOG.md PRIVACY.md SECURITY.md plugins/gece-vardiyasi/README.md
python tools/package.py
```

## Kaynak ve lisans

Artan agent kullanımını gece harcama fikri, Erkam Yaman'ın [sleepytoken](https://github.com/erkamyaman/sleepytoken) projesinden geliyor. Bu ayrı bir uygulamadır, o projeyle bağı yoktur.

[MIT](LICENSE).
