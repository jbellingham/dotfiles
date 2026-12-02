# Dotfiles

Managed with [yadm](https://yadm.io). Files live in `~` and yadm tracks them in place. There are no symlinks.

## Set up a fresh MacBook

One command does everything below. Safe to re-run.

```sh
bash <(curl -fsSL https://raw.githubusercontent.com/jbellingham/dotfiles/trunk/install_osx.sh)
```

What `install_osx.sh` runs, in order:

1. Xcode command line tools, then Homebrew.
2. `yadm` and `git`.
3. `yadm clone` over HTTPS into `~`, then switches the remote to SSH. On a fresh Mac it replaces stock dotfiles such as `.zshrc`.
4. `brew bundle` from `~/Brewfile`.
5. oh-my-zsh, its plugins, and tmux's plugin manager.
6. `mise install`.
7. `~/osx_defaults.sh`.
8. A FileVault check.

You need to do these by hand:

- Click through the Xcode tools installer when it appears.
- Enter your password once when asked.
- Put your SSH key in place. 1Password's SSH agent works. Test with `ssh -T git@github.com`.
- Sign in to 1Password, the App Store, GitHub (`gh auth login`) and Claude Code. Mac App Store items in the Brewfile need the App Store sign-in first.
- Set the terminal font. Ghostty uses `Monaspace Argon` (`font-monaspace` in the Brewfile).
- Point Alfred at its synced settings: Preferences > Advanced > Syncing > Set preferences folder, then choose `~/.config/alfred`. Needs the Powerpack licence.
- Create https://gist.github.com/jbellingham/b611568eab6c5b431ed60ab2e6fbd77a locally to be able to run the "Dev Environment" Alfred workflow
- Sync shell history: `atuin login`, then `atuin sync`. The username, password and key are in Bitwarden. First time ever: `atuin import auto`, `atuin register`.
- Restore `~/.zshrc.work` and `~/.config/fish/work.fish` from 1Password. They hold work-only config and stay out of git.
- Install codegraph: `curl -fsSL https://raw.githubusercontent.com/colbymchenry/codegraph/main/install.sh | sh`. Claude Code's prompt hook calls it.
- Quit and reopen the terminal.

Want antidote instead of oh-my-zsh? Add `--antidote` to the command:

```sh
bash <(curl -fsSL https://raw.githubusercontent.com/jbellingham/dotfiles/trunk/install_osx.sh) --antidote
```

This only installs antidote. Your `.zshrc` must already load it, or the script warns. See "Move from oh-my-zsh to antidote" below.

## Daily use

```sh
yadm status
yadm add <file>
yadm commit -m "type(scope): message"
yadm push
```

Run `yadm` anywhere. It works like `git` for these files.

## Move from oh-my-zsh to antidote

`~/.zsh_plugins.txt` is ready and does nothing until `.zshrc` loads it. Do this once on this machine. On a fresh machine, do it instead of step 5.

1. Install it: `brew install antidote`
2. In `~/.zshrc`, delete these lines:

   ```sh
   export ZSH=${HOME}/.oh-my-zsh
   DISABLE_UPDATE_PROMPT="true"
   export UPDATE_ZSH_DAYS=10
   plugins=(evalcache brew sudo zsh-autosuggestions macos direnv zsh-syntax-highlighting fzf-tab)
   source $ZSH/oh-my-zsh.sh
   ```

3. Put this where `source $ZSH/oh-my-zsh.sh` was. Keep the `ENABLE_CORRECTION` and `HIST_STAMPS` lines above it.

   ```sh
   source "$(brew --prefix)/share/antidote/antidote.zsh"
   antidote load
   autoload -Uz compinit && compinit
   ```

   Keep the `fzf-tab` zstyle lines below it.
4. Open a new terminal. The first start clones the plugins, so it is slow once.
5. Check that these work: `sudo` double-Escape, Tab completion with fzf-tab, autosuggestions, syntax colours, `brew` completion.
6. Clean up once happy:
   - `rm -rf ~/.oh-my-zsh`
   - Remove `zsh-autosuggestions` and `zsh-syntax-highlighting` from the `Brewfile`. antidote loads its own copies.
   - Add `antidote` to the `Brewfile`.
   - Delete `.p10k.zsh`. `starship` replaced it.

Roll back: restore `.zshrc` with `yadm checkout ~/.zshrc`. This works only until you commit the change.

Notes:
- Plugin order is changed on purpose. The fzf-tab docs say to load it before autosuggestions and syntax-highlighting. Your old list put it last.
- `evalcache` is dropped. Nothing in your shell files calls it.
- `lib` keeps oh-my-zsh's history, correction and key bindings. Remove that line later to see what you really use.
- After editing `.zsh_plugins.txt`, antidote rebuilds its cache on the next start.

## Not captured by yadm

Set these up by hand on a new Mac.

- **Touch ID for sudo.** Create `/etc/pam.d/sudo_local` with the line `auth sufficient pam_tid.so`.
- **Cron job.** After cloning `~/second-brain`, add a daily 09:15 job with `crontab -e` that runs its `snippets/scripts/export-claude-sessions.rb` with `/usr/bin/ruby`. Copy the exact line from `crontab -l` on the old Mac.

- **Local dev DNS.** `puma-dev` is in the Brewfile but not set up. Per its docs, run `sudo puma-dev -setup` then `puma-dev -install`. Not tested here.
- **Secrets and credentials.** `~/.ssh` and `~/.aws` are in 1Password. Everything else is recreated, not copied: `~/.netrc` (the mobile app build writes it), `~/.wakatime.cfg`, `~/.granted`, and the work repos' `.env` files.
- **Shell history.** Synced by Atuin, not git. Keep the Atuin key (`atuin key`) in Bitwarden. It is encrypted on your machine before upload, and without the key synced history is unreadable.
- **Other home items to copy or leave behind:** `~/bin`, `~/.talisman*`, `~/.git-template`, `~/.serverlessrc`, `~/.logseq`, `~/Documents`.
- **Claude Code.** `~/.claude.json` (MCP servers, may hold tokens) is not tracked. Log in and re-add MCP servers. The hooks `settings.json` uses are tracked. Then:
  - Clone `git@github.com:jbellingham/llm-wiki.git` to `~/wiki` and follow its README to restore the vault. `~/.claude/skills/wiki-todo` links into it.
  - Clone `git@github.com:jbellingham/agent-harness.git` to `~/dev/agent-harness`. The `harness-*` skills and agents in `~/.claude` link into it, and the harness rebuilds its agents on setup.
  - Start the weekly writing-profile job: `launchctl load ~/Library/LaunchAgents/com.jbellingham.writing-profile-refresh.plist`.
  - Handover docs (`~/.claude/handovers/`), `.remember/` folders and project memory (`~/.claude/projects/*/memory`) stay on the old Mac.

## Known gaps

- Work-only shell config lives in `~/.zshrc.work` and `~/.config/fish/work.fish`. Both load only if present.
- `.zshrc` and `.zprofile` hard-code `/Users/jessebellingham`.
- `~/dev/dotfiles` is a plain clone of this repo, not managed by yadm. It can go stale.
- `nix-darwin-config/` is not applied. `darwin-rebuild` is not installed.
- `.winget` and `install-linux.sh` are for other platforms.
