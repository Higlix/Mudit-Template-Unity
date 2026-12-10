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
- the scope prefabs: Root, Boot and MainMenu
- the view prefabs
- the data assets: `AppData`, `AudioData`, `SceneUIDatabase`, `ScopeRegistryData`, `ServiceData`, `VContainerSettings`
- art and sounds
- the scripts below

Once imported, these files belong to the game. Changes here only reach games that import the sample again.

## Files

| File | What it does |
|---|---|
| `Samples~/Default Setup/Scripts/LifetimeScopes/MainMenuLifetimeScope.cs` | MainMenu's scope (empty, but it must exist: see Gotchas). |
| `Samples~/Default Setup/Scripts/LifetimeScopes/GamePlayLifetimeScope.cs` | GamePlay's scope (empty). |
| `Samples~/Default Setup/Scripts/Views/MainMenuView.cs` | Demo menu view: start the game through `ISceneLoaderService`. |
| `Samples~/Default Setup/Scripts/Views/GamePlayView.cs` | Demo in-game view: back to the menu. |

## Gotchas

- **The old `TestWorker` is gone** (#3). It ran save self-tests on every main-menu load and deleted every save. Those checks are now package tests ([Save](Save.md)). Games that imported an older sample should delete their copy (Unland Snow did in Higlix/UnlandSnow#13).
- **Scene scope names matter:** "MainMenuLifetimeScope" and "GamePlayLifetimeScope" contain their scene's name, which is how `SceneLoaderService` finds them ([SceneLoading](SceneLoading.md)).
- **Sample files have `.meta` files with fixed GUIDs.** Keep them when editing, so prefab and scene references survive.
