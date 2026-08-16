# Getting the videos onto the user's machine

## The three machines

Sort out which one you're on before promising anything.

| | Reaches the user's disk | Reaches TikTok/IG/YouTube |
|---|---|---|
| Cowork cloud sandbox (`Bash`) | no | **no** — egress is allowlisted to package registries |
| Device bridge (`device_bash`) | yes | no |
| Cowork running on the user's computer (`Bash`) | yes | yes |
| The user's Chrome (`claude-in-chrome`) | — | yes, and logged in |

So in the cloud, the only things that can actually touch a video are the user's Chrome and the user's own shell. Discovery goes through Chrome; downloading goes through a script you hand them. `ugc_tool.py preflight` tells you which situation you're in — run it rather than guessing.

Don't try to run `yt-dlp` through `device_bash`. It fails on DNS and the error message doesn't explain why.

## The sequence

1. Download into a local folder here (`./downloads`).
2. `SendUserFile` on each video — this both shows it in the chat and returns a `file_uuid`.
3. `mcp__remote-devices__device_commit_files` with `[{fileUuid, devicePath}]` for each.

Send `manifest.csv` across too. It's the attribution record and it's tiny.

## Limits that will bite you

| Limit | Value | What to do |
|---|---|---|
| Files per commit call | 50 | Batch |
| Bytes per file | 20 MB | Short-form video is 2–10 MB, so rare — but a 3-minute 1080p clip can exceed it. Re-encode with `ffmpeg -crf 30 -vf scale=-2:720` rather than dropping the file. |
| Bytes per commit call | 100 MB | Batches of ~10 videos are comfortable |

## Folder access

If no folder is connected, call `device_request_folder_access` **once**, for the destination the user named, with a one-line reason. Each dialog spends their attention — asking twice reads badly, and asking for their whole home directory reads worse.

Pick a sensible default if they didn't name one (`~/Downloads/ugc/<product-slug>`) and say where you're putting things, rather than stalling on a question with an obvious answer.

## When there's no device

If the desktop isn't connected or the user declines, zip the folder and deliver it in chat:

```bash
cd downloads && zip -r ../ugc-<product-slug>.zip . && cd ..
```

Then `SendUserFile` the zip and mention in one line that they can drop it wherever they like, or that you can place it on their Mac once the desktop app is open. Don't retry the bridge in a loop.

## The gallery itself

Deliver `gallery.html` with `SendUserFile`, then pass the returned `file_uuid` to `mcp__remote-devices__create_artifact` so it persists in their artifact gallery across sessions. A UGC board gets reopened; a chat attachment gets lost.

If the artifact call isn't available (no desktop connected), `SendUserFile` alone still renders it — the page is fully self-contained.
