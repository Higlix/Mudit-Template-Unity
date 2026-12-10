---
summary: AudioService: crossfaded music, a pooled sound-effect player, per-channel volume, and the AudioData asset of keyed clips.
system: Audio
paths:
  - Runtime/Services/AudioService.cs
  - Runtime/Interfaces/Services/IAudioService.cs
  - Runtime/ScriptableObjects/Data/AudioData.cs
  - Runtime/Enums/AudioChannel.cs
related: [Boot]
---

# Audio

**`IAudioService` plays clips by key**, taken from the `AudioData` asset:

| Call | What it does |
|---|---|
| `PlayMusic(key, fade)` | Crossfades between two music sources. Asking for the track already playing leaves it playing. |
| `PlaySfx(key, pitch)` | Plays from a pool of `AudioSource`s: 10 to start, and it grows as needed. |
| `StopMusic()` | Stops the music. |
| `SetVolume(channel, v)` | Sets the volume for `Master`, `Music` or `Sfx`. `OnVolumeChanged(channel)` reports changes. |

Music can go through an optional mixer group (`AudioData.MusicGroup`), for effects like a pitch shift.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/AudioService.cs` | Music crossfade on two sources, pooled SFX, channel volumes with change observables. |
| `Runtime/Interfaces/Services/IAudioService.cs` | The audio interface. |
| `Runtime/ScriptableObjects/Data/AudioData.cs` | Asset: default volumes, the music mixer group, and keyed music, SFX and UI clips (`AudioEntry`: key, clip, volume). |
| `Runtime/Enums/AudioChannel.cs` | `Master`, `Music`, `Sfx`. |

## Gotchas

- **Keys are strings** that must match an entry in `AudioData` (music, SFX and UI lists share one key space). An unknown key logs a warning and plays nothing.
