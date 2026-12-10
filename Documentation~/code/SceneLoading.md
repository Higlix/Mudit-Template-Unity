---
summary: Moving between scenes: SceneLoaderService (loading screen, progress bar, scene scope lookup, UI setup), LoadingService, and the static helpers (progress filler, retry with backoff).
system: SceneLoading
paths:
  - Runtime/Services/SceneLoaderService.cs
  - Runtime/Services/LoadingService.cs
  - Runtime/Interfaces/Services/ISceneLoaderService.cs
  - Runtime/Interfaces/Services/ILoadingService.cs
  - Runtime/StaticHelpers/
related: [Boot, UI]
---

# SceneLoading

`ISceneLoaderService.LoadSceneAsync(sceneName, showLoadingScreen = true)` is the one way to change scenes. It runs these steps:
1. Shows the loading canvas.
2. Starts `SceneManager.LoadSceneAsync` and fills the loading screen's progress image while it runs.
3. Waits for the load to finish.
4. Finds the new scene's `LifetimeScope`.
5. Binds it to `UIService` and sets up the scene's views ([UI](UI.md)).
6. Logs `[SceneLoader] Loaded '<scene>'.`
7. Hides the loading canvas.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/SceneLoaderService.cs` | Loads a scene with the loading screen and progress bar, finds its scope, sets up its UI. |
| `Runtime/Services/LoadingService.cs` | Shows and hides the loading canvas, and finds its progress image. |
| `Runtime/Interfaces/Services/ISceneLoaderService.cs` | `LoadSceneAsync`. |
| `Runtime/Interfaces/Services/ILoadingService.cs` | `Show` and `Hide`. |
| `Runtime/StaticHelpers/ImageFiller.cs` | `ProgressBarFiller.FillProgressBarAsync`: fills an image while an `AsyncOperation` runs. |
| `Runtime/StaticHelpers/RetryLoad.cs` | `RetryLoad.WithBackoff`: re-runs a load action after a delay, linear (1, 2, 3 … s) or exponential (2, 4 … 256 s), at most 8 times; the caller keeps the attempt count in a `RefInt`. |

## Gotchas

- **An error on every load when the loading screen has no progress image.** If `LoadingService` finds no progress image, `ProgressBarFiller` logs the **error** "ProgressBarFiller: progressImage or asyncOperation is null", even though the load works. Games see this as known noise. Giving the loading canvas a progress image avoids it.
- **The scene's scope is found by GameObject name.** `FindSceneLifetimeScope` takes the first `LifetimeScope` whose GameObject name **contains the scene name**, for example "GamePlayLifetimeScope" for "GamePlay". A scope named otherwise isn't found, and views get no scene injection. It also logs every scope it checks ("Scope: …").
- **Always load through this service,** not `SceneManager` directly. Otherwise the scene's views are never set up.
