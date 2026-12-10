---
summary: The Default Setup sample (scenes, prefabs, data assets and scripts) that a game imports to start: per-scene scopes, demo views, a sample root service and the save self-test.
system: Samples
paths:
  - Samples~/Default Setup/Scripts/
related: [Boot, UI, Save]
---

# Samples

**Default Setup** (Package Manager → Mudit Core → Samples → Import) copies a working skeleton into the game:
- the Boot, MainMenu and GamePlay scenes
- the scope prefabs: Root, Boot, MainMenu and `TestRoot`
- the view prefabs
- the data assets: `AppData`, `AudioData`, `SceneUIDatabase`, `ScopeRegistryData`, `ServiceData`, `VContainerSettings`
- art and sounds
- the scripts below

Once imported, these files belong to the game. Changes here only reach games that import the sample again.

## Files

| File | What it does |
|---|---|
| `Samples~/Default Setup/Scripts/LifetimeScopes/TestRootLifetimeScope.cs` | A root scope subclass adding a sample root service (`ITestService`/`TestService`). |
| `Samples~/Default Setup/Scripts/LifetimeScopes/MainMenuLifetimeScope.cs` | MainMenu's scope: registers `TestWorker` and `TestSpeaker`. |
| `Samples~/Default Setup/Scripts/LifetimeScopes/GamePlayLifetimeScope.cs` | GamePlay's scope (empty). |
| `Samples~/Default Setup/Scripts/Views/MainMenuView.cs` | Demo menu view: start the game through `ISceneLoaderService`. |
| `Samples~/Default Setup/Scripts/Views/GamePlayView.cs` | Demo in-game view: back to the menu. |
| `Samples~/Default Setup/Scripts/TestWorker.cs` | Runs `SaveService` and `SaveSlotManager` self-tests (plain, compressed, encrypted, typed, exists, delete) when MainMenu opens. Also `TestSpeaker`. |

## Gotchas

- **`TestWorker` deletes every save slot** (`Test_DeleteAllAsync`) on every main-menu load. It's a demo of the save service, not something to ship. These self-tests belong in real package tests. Games should drop it from their MainMenu scope (Unland Snow: Higlix/UnlandSnow#13).
- **Scene scope names matter:** "MainMenuLifetimeScope" and "GamePlayLifetimeScope" contain their scene's name, which is how `SceneLoaderService` finds them ([SceneLoading](SceneLoading.md)).
- **Sample files have `.meta` files with fixed GUIDs.** Keep them when editing, so prefab and scene references survive.
