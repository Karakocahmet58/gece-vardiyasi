# Gece Vardiyası

A skill for giving your coding agents work while you sleep. In the evening you and Claude write a plan and you approve it. A Python script in the plugin then runs Codex, Claude Code, OpenCode or Copilot on copies of your projects until morning. The next day Claude goes through the results with you. "Gece vardiyası" is Turkish for "night shift". The instructions and the script's messages are in Turkish.

Sen uyurken kodlama agent'larına iş yaptıran skill. Türkçe açıklama aşağıda.

## What it does

1. Claude writes a plan with you: the tasks, how to tell that each one is done, and which test command checks it.
2. A check run tells you which agents are ready and tries whether the sandbox really blocks outside writes and the internet. It starts no agent.
3. You start the night yourself in your own terminal. Each agent takes a different task. When one reaches its usage limit, another one can take over its task.
4. When an agent says a task is done, the script runs your test command itself in the sandbox. If it fails, the output goes back to the agent.
5. In the morning there is a report. If you want a result, the script brings it to your project as a separate branch. It never merges or publishes.

## Example prompts

1. "Ben uyurken magaza projesindeki kupon hatasını düzeltsinler, sabaha hazır olsun." (Fix the coupon bug in the shop project while I sleep, have it ready by morning.)
2. "Bu projedeki TODO'lardan gece yapılabilecek iki iş seç ve plan hazırla." (Pick two TODOs in this project that can be done overnight and prepare a plan.)
3. "Dün geceki raporu oku, hangi sonuçları almaya değer söyle." (Read last night's report and tell me which results are worth taking.)

## What you need

Python 3.9 or later, git, and at least one of the four agents, signed in. The sandbox comes from Codex. Without a working Codex sandbox, Codex is not used and your tests are not run at night, so finished tasks are marked as unchecked.

## What it runs, sends and reads

- The agents run with your own accounts and spend your usage. They send the task, and the project files they read, to their own providers, as they do when you use them by hand.
- The setup commands in the plan run before the agents, with internet access and without the sandbox. You see them before you approve the plan.
- Codex runs its commands in its own sandbox with no internet. Claude Code, OpenCode and Copilot get no permission to run commands and may only edit files. This second limit depends on those programs' own permission settings.
- Before each night the script opens a connection to 1.1.1.1 and closes it, to test that the sandbox blocks the internet. No data is sent.
- If you put a notification address in the plan, the script sends it the number of tasks and their states. Task names and code are not sent. There is no address by default.
- Web search is off unless you turn it on for a task. With it on, a hostile page could trick an agent into leaking project content.
- To show remaining usage, the script asks Claude Code for its usage report and reads the usage percentages from Codex's session files. It does not read your conversations.
- Environment variables that look like keys are not passed to the agents, so a subscription is used and not a paid key.
- Everything is stored in a folder in your home directory. The author receives nothing.

The Codex sandbox limits writing, not reading: Codex can read other files on your computer.

## Troubleshooting

- "Sandbox YOK" in the check run: Codex is missing, old, or its sandbox is not set up. The skill has steps for each system.
- An agent is not used: the check run prints the reason. The usual one is an old version.
- A task stopped with a question: answer it with Claude and continue the same night folder.
- A test passes by hand and fails at night: it probably needs the internet or a file outside the project.

## Limits

- This is an early version. It has been tested with stand-in agents, not yet with a full night of real ones. Start with one small task.
- "Doğrulandı" (verified) only means that your test command passed. Read the changes before you take them.
- Agents work on the last commit. Uncommitted changes are left out.

## Help

Report problems at [GitHub issues](https://github.com/Karakocahmet58/gece-vardiyas-/issues), and security problems as described in [SECURITY.md](https://github.com/Karakocahmet58/gece-vardiyas-/blob/main/SECURITY.md). The [privacy notes](https://github.com/Karakocahmet58/gece-vardiyas-/blob/main/PRIVACY.md) list the same data points.

The idea of using leftover agent usage overnight comes from [sleepytoken](https://github.com/erkamyaman/sleepytoken) by Erkam Yaman. This is a separate implementation and is not affiliated with it.

## Türkçe

Akşam Claude ile bir plan hazırlayıp onaylarsın. Betik sabaha kadar agent'ları projelerinin kopyalarında çalıştırır, her agent ayrı bir iş alır. Agent "bitti" dediğinde test komutunu betik kendisi çalıştırır, geçmezse iş agent'a geri döner. Sabah raporu Claude ile okursun ve istediğin sonucu ayrı bir dal olarak alırsın.

Agent'lar senin hesabınla çalışır, okudukları proje dosyalarını kendi servislerine gönderir. Plandaki hazırlık komutları internete açık ve sandbox dışında çalışır. Yazara hiçbir veri gitmez. Bildirim adresi verirsen oraya yalnızca iş sayıları ve durumları gider.

Bu erken bir sürüm. Sahte agent'larla test edildi, gerçek agent'larla tam bir gece henüz denenmedi. İlk gece tek ve küçük bir iş ver. Örnek istekler yukarıdaki Example prompts bölümünde.
