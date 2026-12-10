---
summary: How an app starts: the root scope and its services, the boot scope, the boot sequence, the editor redirect to Boot, and the data assets that configure it all.
system: Boot
paths:
  - Runtime/Boot/
  - Runtime/LifetimeScopes/
  - Runtime/Interfaces/Services/IRootService.cs
  - Runtime/ScriptableObjects/Data/AppData.cs
  - Runtime/ScriptableObjects/Data/ScopeRegistryData.cs
  - Runtime/ScriptableObjects/Data/ServiceData.cs
  - Editor/
related: [UI, SceneLoading, Save, Audio, Monetization, Samples]
---

# Boot

Mudit Core is built on VContainer, with UniTask for async work and MessagePipe for messaging. An app starts like this:

1. **VContainer creates the `RootLifetimeScope` prefab.** `VContainerSettings` points at the prefab; `VContainerSettingsPreloader` (Editor) makes sure Unity preloads those settings. The root scope lives for the whole app.
2. **`RootLifetimeScope.Configure` registers every service** as its interface plus `IRootService`. Each one can be switched off with a toggle on the prefab:
   - `SceneLoaderService`
   - `SaveService` and `SaveSlotManager`
   - a payment service (Android, iOS, or a mock in the Editor)
   - `FirebaseAnalyticsService`, only with `MUDIT_FIREBASE`
   - `AdsService`, only with `MUDIT_LEVELPLAY`
   - `AudioService`
   - `UIService`
   - `LoadingService`, given the loading canvas

   It also registers `SingleEntryPoint`, `ScopeRegistryData` and the `RootGameObject`.
3. **`SingleEntryPoint.Start` boots the app.**
   - It creates the `BootLifetimeScope` (found in `ScopeRegistryData`) as a child scope. That scope holds `AppData`, `ServiceData` and `AppBootstrapper`.
   - `AppBootstrapper.BootAsync` awaits `InitializeAsync(ServiceData)` on every `IRootService`, **in registration order**.
   - It then disposes the boot scope and loads `ScopeRegistryData.AfterBootSceneName`, usually MainMenu.
4. **The Editor redirect.** Pressing Play in any scene other than Boot makes `EditorBootStrapper` remember that scene, load Boot, boot, then load the remembered scene.

Step-by-step project setup is in [the setup guide](../guides/setup.md).

## Files

| File | What it does |
|---|---|
| `Runtime/LifetimeScopes/RootLifetimeScope.cs` | The app-wide scope: registers every service behind its toggles and `#if` defines, the entry point, MessagePipe, and `RootGameObject` (the persistent root and its transform). Games subclass it and override `ConfigureLocalRootLifetimeScope` to add their own root services. |
| `Runtime/LifetimeScopes/BootLifetimeScope.cs` | The short-lived boot scope: `AppData`, `ServiceData` and `AppBootstrapper`. |
| `Runtime/Boot/SingleEntryPoint.cs` | Runs the boot sequence, then loads the after-boot scene (or, in the Editor, the scene Play was pressed in). |
| `Runtime/Boot/AppBootstrapper.cs` | Awaits `InitializeAsync` on every `IRootService` in order. |
| `Runtime/Boot/EditorBootStrapper.cs` | Editor only: before the first scene loads, redirects to the scene named "Boot" and remembers the original as `TargetScene`. |
| `Runtime/Interfaces/Services/IRootService.cs` | The one interface every booted service implements: `UniTask InitializeAsync(ServiceData)`. |
| `Runtime/ScriptableObjects/Data/ServiceData.cs` | Settings handed to every service at boot: IronSource and save config, store IDs, game name, analytics and ads keys. `SaveConfig` defaults to a new one, so a `ServiceData` made in code works. |
| `Runtime/ScriptableObjects/Data/ScopeRegistryData.cs` | Scope prefabs by type (`Get<T>()`), and the scene to load after boot. |
| `Runtime/ScriptableObjects/Data/AppData.cs` | App settings: a `Debug` flag and a target `FPS`. |
| `Editor/VContainerSettingsPreloader.cs` | Adds the project's `VContainerSettings` to Preloaded Assets when it's missing. VContainer only finds its settings there, and an imported sample can't set it. |

## Gotchas

- **The Boot scene must be named exactly "Boot".** `EditorBootStrapper` has the name hardcoded.
- **Registration order is initialization order.** A service whose `InitializeAsync` needs another service's must be registered after it.
- **Boot runs before every Play session, tests included.** Under the Test Runner, Play mode starts in the test scene; `EditorBootStrapper` redirects to Boot, then `SingleEntryPoint` returns to the test scene. A game's PlayMode test should open scenes through `ISceneLoaderService`, not by loading Boot.
- **`AppData.FPS` and `AppData.Debug` aren't applied anywhere yet.** They're registered at boot, but nothing reads them.
- **Analytics and ads need their SDK defines.** With the toggle on and the define missing, the root scope logs a warning and skips the service.
