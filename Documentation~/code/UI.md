---
summary: The UI system: UIView screens with transitions, the per-scene view registry, how UIService shows, stacks and hides views, plus small UI helpers.
system: UI
paths:
  - Runtime/Services/UIService/
  - Runtime/Interfaces/Services/IUIService.cs
  - Runtime/ScriptableObjects/Database/
  - Runtime/Serializables/SceneUIViewPrefabs.cs
  - Runtime/Serializables/ViewRegistryData.cs
  - Runtime/Enums/InstantiationMode.cs
  - Runtime/UI/
related: [Boot, SceneLoading]
---

# UI

**A screen is a `UIView`**, a MonoBehaviour on a prefab.
- It has a `CanvasGroup` and a show and a hide transition: fades, slides, scales and combinations (`TransitionType`).
- It can be an **overlay**, which opens on top without hiding the view below.
- Views get dependencies through VContainer `[Inject]` methods, from the scene's scope.

**`UIService` manages them per scene.** After a scene loads, `SceneLoaderService` calls two methods on it:
1. `BindSceneContainer(sceneScope.Container)`, so views are injected from the scene's scope.
2. `SetUIViewPrefabsAsync(sceneName)`, which looks up the scene in `SceneUIDatabase`, clears the stack, instantiates the views, and shows the first one.

Instantiation follows the scene's `InstantiationMode`:
- **Eager:** all views are made at scene load.
- **Lazy:** only the first view is made at load; the others are made on their first `Show`.

**Navigating:**
- `Show<T>(args)` pushes a view, hiding the one below unless the new view is an overlay.
- `Back()` pops the top view.
- `Hide<T>()` only hides the view on top.
- `CurrentView` is an observable of the view on top.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/UIService/UIService.cs` | Per-scene view setup, the view stack, `Show`/`Hide`/`Back`/`GetView`, lazy creation, injection from the scene container. Creates its own overlay canvas under the root. |
| `Runtime/Services/UIService/UIView.cs` | Base class for screens: `Initialize`, `OnShow(args)`, `OnHide`, transitions, the overlay flag. Also `TransitionType` and `TransitionConfig`. |
| `Runtime/Interfaces/Services/IUIService.cs` | The service's interface. |
| `Runtime/ScriptableObjects/Database/SceneUIDatabase.cs` | Asset: the views for each scene, by scene name. |
| `Runtime/Serializables/SceneUIViewPrefabs.cs` | One scene's entry: its name, its view registry and its instantiation mode. |
| `Runtime/Serializables/ViewRegistryData.cs` | An ordered list of view prefabs. `GetPrefab<T>()` finds one by exact component type, and the first is shown on load. |
| `Runtime/Enums/InstantiationMode.cs` | `Eager` or `Lazy`. |
| `Runtime/UI/Utility/SafeArea.cs` | Fits a panel to the device's safe area (notches, home bar), with simulated devices in the Editor. |
| `Runtime/UI/Utility/HoverForever.cs` | Bobs an element up and down on a sine wave. |
| `Runtime/UI/Utility/RotateForever.cs` | Spins an element continuously. |

## Gotchas

- **`Show<T>` only finds views in the current scene's registry, by exact type.** A view missing from the scene's `SceneUIDatabase` entry logs "UIService: Could not find view prefab for type …". A subclass doesn't match its base class.
- **The scene name in `SceneUIDatabase` must match the Unity scene name exactly.**
- **`Hide<T>()` only hides the view on top,** and warns otherwise. Use `Back()` to pop.
