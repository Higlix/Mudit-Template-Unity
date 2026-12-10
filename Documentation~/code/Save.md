---
summary: Saving: SaveService (keyed or typed saves, plain/compressed/encrypted, versioned envelopes) and SaveSlotManager (numbered slots and the active slot).
system: Save
paths:
  - Runtime/Services/SaveService/
  - Runtime/Services/SaveSlotManager/
  - Runtime/Interfaces/Services/ISaveService.cs
  - Runtime/Interfaces/Services/ISaveSlotManager.cs
  - Runtime/Interfaces/Services/ISaveableData.cs
  - Runtime/Interfaces/Services/SaveResult.cs
  - Runtime/Enums/SaveMode.cs
  - Runtime/Serializables/Configurations/SaveConfig.cs
  - Runtime/AssemblyInfo.cs
  - Tests/Editor/
related: [Boot, Samples]
---

# Save

**`ISaveService` saves data in two ways:**
- by key: `SaveAsync(key, data)` and `LoadAsync<T>(key)`
- by type, for `ISaveableData`: `SaveAsync(data)` and `LoadAsync<T>()`

Files go under `Application.persistentDataPath/saves`. `SaveSerializer` wraps the data in a versioned `SaveEnvelope`, as JSON, then applies the `SaveMode`:
- `Plain`
- `Compressed` (GZip)
- `Encrypted` (AES, the default)
- `EncryptedCompressed`

A load returns `SaveResult<T>`: success, data and version.

**`ISaveSlotManager` handles numbered slots** (`SaveConfig.maxSlots`, 3 by default). Each slot is a `saves/slot_<n>` folder. The active slot is remembered in `slot_index.json`, and setting it points the save service's base path at that slot.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/SaveService/SaveService.cs` | Keyed and typed save/load, exists, delete, delete all; base path. Warns when the encryption key is still the placeholder. |
| `Runtime/Services/SaveService/SaveSerializer.cs` | Envelope, JSON, GZip and AES; serialize and deserialize. |
| `Runtime/Services/SaveService/SaveEnvelope.cs` | The versioned wrapper written to disk. |
| `Runtime/Services/SaveSlotManager/SaveSlotManager.cs` | Slots: create, delete, list, check, set active (persisted in `slot_index.json`). |
| `Runtime/Interfaces/Services/ISaveService.cs` | The save interface. |
| `Runtime/Interfaces/Services/ISaveSlotManager.cs` | The slot interface. |
| `Runtime/Interfaces/Services/ISaveableData.cs` | Data that knows its own save key, for typed save/load. |
| `Runtime/Interfaces/Services/SaveResult.cs` | Load result: success, data, version; `Fail()`. |
| `Runtime/Enums/SaveMode.cs` | `Encrypted`, `Plain`, `Compressed`, `EncryptedCompressed`. |
| `Runtime/Serializables/Configurations/SaveConfig.cs` | Encryption key and max slots (in `ServiceData`). |
| `Runtime/AssemblyInfo.cs` | Lets `Mudit.Core.Tests` see internals, for `RootOverride`. |
| `Tests/Editor/SaveTests.cs` | In the `Mudit.Core.Tests` assembly (editor only, `UNITY_INCLUDE_TESTS`). Save and slot tests in a temporary folder: every `SaveMode` round-trips, typed saves, exists/delete/delete all, a missing key fails, overwrite, slots create/delete/list, slots keep data apart, the active slot survives a restart, out-of-range slots throw. |

## Gotchas

- **Change the encryption key** in `ServiceData → SaveConfig` before shipping. Until then `SaveService` warns at boot.
- **Tests never touch real saves.** Both services save under `Application.persistentDataPath/saves` unless their `internal RootOverride` is set before `InitializeAsync`; only the test assembly can set it. A new save test must use the same temporary-folder setup as `SaveTests`.
- **Async tests in EditMode go through `Run(...)`** in `SaveTests`, a real `yield return` iterator around `UniTask.ToCoroutine`. Returning `UniTask.ToCoroutine` directly from a `[UnityTest]` or `[UnitySetUp]` crashes the EditMode runner with a `NullReferenceException` in `SetEnumeratorPC`.
- **Running these tests** needs a game whose `Packages/manifest.json` lists the package under `"testables": ["com.mudit.core"]`. They then show up beside the game's own EditMode tests.
